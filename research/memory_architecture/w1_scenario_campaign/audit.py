"""Black-box fixture/output checker. No imports from generator, harness, or fixture reducer."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(path):
    with Path(path).open() as f:
        for line in f:
            yield json.loads(line)
def canonical(x): return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def ms(day,hour):return int((dt.datetime(2027,1,1,tzinfo=dt.timezone.utc)+dt.timedelta(days=day,hours=int(hour[:2]),minutes=int(hour[3:5]))).timestamp()*1000)
def checks(rows,variant):
    dates=[(ms(*p["as_of"]),ms(*p["effective"])) for p in json.loads((HERE/"expected_reads.json").read_text())["probes"] if "effective" in p]
    cfg=json.loads((HERE/"expected_reads.json").read_text()); wanted_scope=("T00","A")
    facts={}; seq=0; prev=-1; matching=0; news=[]; windows=[]; reports=[]; plans=[]; duties=[]; proofs=[]; foreign=0; background=0
    for r in rows:
        seq+=1
        if r["fixture_seq"]!=seq or r["observed_ms"]<prev:raise ValueError("non-contiguous or time reversal")
        prev=r["observed_ms"]
        if r["source_id"].startswith("bg-"): background+=1
        if (r["tenant"],r["book"])!=wanted_scope:
            foreign+=1;continue
        matching+=1;k=r["kind"];p=r["payload"]
        if k=="ref_revision" and r["role"]=="reference": windows.append(r)
        if k=="report": reports.append(r)
        if k=="plan": plans.append(r)
        if k=="duty" and r["role"]=="duties" and r["source_id"]==cfg["duty_id"]: duties.append(r)
        if k=="delivery" and r["role"]=="duties": proofs.append(r)
    if len(duties)!=1 or len(reports)!=1:raise ValueError("missing unique duty/report")
    duty=duties[0];raw=duty["payload"]["body"].encode();i,j=cfg["span"]
    checks=[{"case":"UTF-8 byte span and exact due time","got":[raw[i:j].decode(),duty["payload"]["due_ms"]],"expected":[cfg["phrase"],cfg["due_ms"]]}]
    for probe in cfg["probes"]:
        typ=probe.get("case");expected=probe.get(variant,probe.get("expect"))
        if "effective" in probe:
            # Restrict the read by observation and valid time *before* choosing revision.
            know,when=ms(*probe["as_of"]),ms(*probe["effective"])
            visible=[r for r in windows if r["observed_ms"]<=know and r["payload"]["valid_start"]<=when<r["payload"]["valid_end"]]
            got=visible[-1]["payload"]["value"] if visible else None
        elif typ=="original_report":
            got=reports[0]["payload"]["source_revision"]
        elif typ=="duty":
            know=ms(*probe["as_of"]);deadline=duty["payload"]["due_ms"]
            delivery=[r for r in proofs if r["observed_ms"]<=know and r["payload"]["delivery_key"]==duty["payload"]["delivery_key"] and r["payload"]["duty_id"]==duty["source_id"]]
            got=("closed_late" if delivery[0]["observed_ms"]>deadline else "closed_on_time") if delivery else "late_open" if know>deadline else "due" if know==deadline else "open"
        elif typ=="woken_dependents":
            old={r["payload"]["supersedes"] for r in windows if "supersedes" in r["payload"]}
            got=sorted(r["source_id"] for r in plans if r["payload"]["mutable_work"] and r["payload"]["source_revision"] in old)
        else:raise ValueError("unrecognized probe")
        checks.append(dict(case=probe["name"],got=got,expected=expected))
    return dict(checker="independent raw-fixture self-consistency (not candidate Memory)",records=seq,background=background,
                outside_focal_book=foreign,checks=checks,passed=all(c["got"]==c["expected"] for c in checks))
def audit_wire(inputs,outputs):
    cfg=json.loads((HERE/"expected_wire.json").read_text()); inp=list(inputs); out=list(outputs)
    if len(inp)!=len(out):return dict(passed=False,error="I/O count mismatch",inputs=len(inp),outputs=len(out))
    actual=[];problems=[]
    for i,o in zip(inp,out):
        scope=[i["tenant"],i["book"]]
        if o.get("seq")!=i["seq"] or o.get("op")!=i["op"]:problems.append(["uncorrelated output",i["seq"]])
        # Different receivers encode scope as a pair, object, or separate columns.
        os=o.get("scope")
        same=(os==scope or os=="/".join(scope) or os==":".join(scope) or os==dict(tenant=scope[0],book=scope[1]) or [o.get("tenant"),o.get("book")]==scope)
        if not same:problems.append(["unverified scope",i["seq"],os])
        if i["op"]=="decision":
            actual.append([*scope,i["request_id"],o.get("verdict"),o.get("reserved_cents"),o.get("projected_cents")])
        if i["op"]!="decision" and str(o.get("status","")).lower() in ("failed","error","invalid","rejected"):problems.append(["nondisposition error",i["seq"],o.get("reason")])
    expected=cfg["decisions"]
    cases=[dict(request=e[:3],expected=e[3:],actual=a[3:],passed=e==a) for e,a in zip(expected,actual)]
    return dict(checker="independently frozen outcomes against candidate stdout",wire_rows=len(inp),cases=cases,problems=problems,
                passed=not problems and expected==actual)
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True)
    raw=s.add_parser("raw");raw.add_argument("raw");raw.add_argument("--variant",choices=["correction","control"],default="correction")
    wire=s.add_parser("wire");wire.add_argument("input");wire.add_argument("output")
    args=p.parse_args();r=checks(read(args.raw),args.variant) if args.cmd=="raw" else audit_wire(read(args.input),read(args.output))
    print(json.dumps(r,indent=2));return 0 if r["passed"] else 1
if __name__=="__main__":raise SystemExit(main())
