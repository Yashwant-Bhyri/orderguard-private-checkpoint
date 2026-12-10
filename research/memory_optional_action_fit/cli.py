"""Compare exact rank-only versus structured action fit under one optional pool."""
import argparse
from pathlib import Path

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native
from . import action_fit as a


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for mode in ("route", "evaluate"):
        cmd = sub.add_parser(mode, allow_abbrev=False)
        names = ["corpus", "enrollment", "links", "experiment"] + (["gold"] if mode == "evaluate" else [])
        for name in names:
            cmd.add_argument("--" + name, type=Path, required=True)
            cmd.add_argument("--" + name + "-sha256", required=True)
    args = p.parse_args(argv)
    try:
        consumers = r.load_enrollment(args.enrollment, args.enrollment_sha256, args.corpus_sha256)
        corpus = r.load_corpus(args.corpus, args.corpus_sha256)
        seeds, arcs = selection.load_links(args.links, args.links_sha256, corpus, consumers,
                                           args.corpus_sha256, args.enrollment_sha256)
        arm, model = native.load_experiment(args.experiment, args.experiment_sha256, args.corpus_sha256,
                                            args.enrollment_sha256, args.links_sha256)
        results, admitted = a.compare(corpus, consumers, seeds, arcs, arm, model)
        if args.action == "evaluate":
            a.annotate(results, admitted, args.gold, args.gold_sha256, args.corpus_sha256, args.enrollment_sha256)
        response = a.output("SHADOW_EVALUATED" if args.action == "evaluate" else "SHADOW_ROUTED", results, model)
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        response = a.output("REFUSED")
    print(r.raw_json(response).decode("utf-8"))
    return 2 if response["status"] == "REFUSED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
