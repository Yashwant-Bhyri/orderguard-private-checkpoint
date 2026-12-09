"""Read the existing local mapper report or a separately enrolled durable paper recovery.
These sources are alternative operator views, not two observations joined onto the same order.
"""
import argparse
import importlib.util
import json
from pathlib import Path

D = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(required=True, dest="source")
    s.add_parser("mapper", help="previous sealed synthetic one-call reports; no durable recovery asserted")
    r = s.add_parser("recovery",help="durable caller intent and separately pinned local paper record, if any")
    r.add_argument("which",choices=("anchored","unknown","anchored-local-unavailable")); r.add_argument("--expected-book");r.add_argument("--expected-original")
    t = s.add_parser("stitched",help="single enrolled SDK handoff and same paper receiver; read only")
    t.add_argument("branch",choices=("unknown","held")); t.add_argument("--expected-book"); t.add_argument("--expected-original")
    a = p.parse_args()
    if a.source=="mapper":
        value = list(load("native_mapper_handback",D/"project.py").all_views())
    elif a.source=="stitched":
        module = load("stitched_order_handback",D.parent/"stitched_order_handback_v1"/"project.py")
        value = module.read_case(a.branch,expected_book=a.expected_book,expected_original=a.expected_original)
    else:
        module = load("durable_attempt_handback",D.parent/"durable_attempt_handback"/"project.py")
        value = module.read(a.which,expected_book=a.expected_book,expected_original=a.expected_original)
    print(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
