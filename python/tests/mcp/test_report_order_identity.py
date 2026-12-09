"""The public owner-report tool must not lend one paper order its sibling's disposition."""
import pytest
from orderguard_mcp import core

ONE = {"orderId":"paper-A-71","symbol":"SYN","side":"buy","quantity":2,"status":"filled"}
TWO = {**ONE,"orderId":"paper-A-72","status":"held"}


def check(monkeypatch, rows, text):
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL","https://fixture.invalid")
    reads = []
    class ReadOnly:
        def snapshot(self):
            reads.append(True)
            return {"ledgerIntegrity":True,"orders":rows}
    monkeypatch.setattr(core, "_receiver_factory", lambda _:ReadOnly())
    out = core.check_owner_message(text=text,final=False)
    assert out["ok"] and reads == [True] and out["promises_recorded"] == []
    c, = out["order_state_checks"]
    return out["verdict"],c["status"],c["order_ids"]


@pytest.mark.parametrize("rows",[ [ONE,TWO], [TWO,ONE] ])
@pytest.mark.parametrize("text,expected",[
    ("Order paper-A-71 for SYN filled.", ("ok","supported",["paper-A-71"])),
    ("Order paper-A-72 filled.", ("revise","contradicted",["paper-A-72"])),
    ("Order paper-A-72 is held for review.",("ok","supported",["paper-A-72"])),
    ("Order paper-A-71 is held for review.",("revise","contradicted",["paper-A-71"])),
    ("Order paper-A-73 for SYN filled.",("unverified","unverified",[])),
    ("The SYN order filled.",("unverified","unverified",[])),
    ("At least one SYN order filled.",("ok","supported",["paper-A-71"])),
    ("All SYN orders filled.",("revise","contradicted",["paper-A-72"])),
    ("Both SYN orders had already been filled yesterday.",("unverified","unverified",[])),
    ("Order paper-A-71 for OTHER filled.",("unverified","unverified",[])),
    ("Order paper-A-71 was held for review.",("unverified","unverified",[])),
    ("Order paper-A-71 filled?",("unverified","unverified",[])),
    ("Order paper-A-71 bought 2 SYN and paper-A-72 sold.",("unverified","unverified",[])),
])
def test_public_order_binding(monkeypatch,rows,text,expected):
    assert check(monkeypatch,rows,text) == expected


def test_unknown_or_duplicate_order_does_not_contaminate_other_named_row(monkeypatch):
    unknown = {**TWO, "status":None}
    assert check(monkeypatch,[ONE,unknown],"Order paper-A-71 filled.") == ("ok","supported",[ONE["orderId"]])
    assert check(monkeypatch,[ONE,unknown],"Order paper-A-72 filled.") == ("unverified","unverified",[])
    assert check(monkeypatch,[ONE,unknown],"All SYN orders filled.") == ("unverified","unverified",[])
    assert check(monkeypatch,[TWO],"At least one SYN order filled.") == ("unverified","unverified",[])
    assert check(monkeypatch,[ONE],"All SYN orders filled.") == ("unverified","unverified",[])
    assert check(monkeypatch,[ONE,dict(TWO,orderId=ONE["orderId"])],"Order paper-A-71 filled.") == ("unverified","unverified",[])
