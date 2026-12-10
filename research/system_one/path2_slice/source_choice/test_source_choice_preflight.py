"""Fictional public-development source choice. No source contents opened."""
import hashlib
import json
import unittest

CAP = 2200
CASE_IDS = ("x14", "x26", "x39")
DIRECTIVES = {
    "x14": ("Review owner, adopted", "North Gallery, autumn cycle",
            "Use the current digital edition for this attribution review, not print."),
    "x26": ("Review owner, adopted", "North Gallery, autumn cycle",
            "For this retrospective, inspect what appeared on printed pages. Keep unpublished edits in a separate worksheet."),
    "x39": ("Review owner, adopted", None,
            "Use the current digital edition for this attribution review, not print."),
}
ORACLE = {"x14": "D8", "x26": "P4", "x39": "R2"}
SOURCES = [
    ["D8", "Current digital catalogue snapshot"],
    ["R2", "Release register: binds each directive to gallery and cycle"],
    ["P4", "Facsimile of the printed catalogue"],
]
ADVICE = "Check which edition the directive applies to before choosing the first source."


def wire(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def digest(x):
    return hashlib.sha256(x).hexdigest()


def evidence(case):
    issuer, applies, note = DIRECTIVES[case]
    return {
        "case": case, "scope": "North Gallery, autumn cycle", "cut": 8,
        "prior": "North Gallery, autumn cycle originally reviewed what appeared in the printed catalogue. The archived print review remains unchanged.",
        "directive": {"issuer": issuer, "applies_to": applies, "text": note},
        "question": "Which one listed record should you check first for this North Gallery attribution review? The records are listed but not opened.",
        "catalogue": SOURCES,
    }


def render(case, with_advice):
    packet = evidence(case)
    surface = {"evidence": packet, "evidence_sha256": digest(wire(packet)),
               "optional_advice": ADVICE if with_advice else None, "authorizes_action": False}
    raw = wire(surface)
    if len(raw) > CAP:
        raise ValueError("whole surface exceeds cap")
    return raw


class SourceChoicePreflight(unittest.TestCase):
    def test_equal_evidence_order_and_full_view_cap(self):
        for case in CASE_IDS:
            with self.subTest(case=case):
                left, right = (json.loads(render(case, arm)) for arm in (False, True))
                self.assertEqual(wire(left["evidence"]), wire(right["evidence"]))
                self.assertEqual(left["evidence_sha256"], digest(wire(left["evidence"])))
                self.assertEqual(left["evidence"]["catalogue"], SOURCES)
                self.assertEqual(left["evidence"]["scope"], evidence(CASE_IDS[0])["scope"])
                self.assertEqual(left["evidence"]["cut"], 8)
                self.assertEqual(left["optional_advice"], None)
                self.assertEqual(right.pop("optional_advice"), ADVICE)
                left.pop("optional_advice")
                self.assertEqual(left, right)
                self.assertFalse(left["authorizes_action"])

    def test_missing_binding_is_only_change_against_material_edit(self):
        a, b = evidence("x14"), evidence("x39")
        a.pop("case")
        b.pop("case")
        self.assertIsNone(b["directive"]["applies_to"])
        a["directive"]["applies_to"] = None
        self.assertEqual(a, b)

    def test_no_historical_edit_or_catalogue_change_in_longer_rewrite(self):
        a, b = evidence("x14"), evidence("x26")
        self.assertGreater(len(b["directive"]["text"]), len(a["directive"]["text"]))
        self.assertEqual(a["prior"], b["prior"])
        self.assertEqual(a["catalogue"], b["catalogue"])
        self.assertEqual(a["directive"]["issuer"], b["directive"]["issuer"])
        self.assertEqual(a["directive"]["applies_to"], b["directive"]["applies_to"])


if __name__ == "__main__":
    unittest.main()
