"""Compare existing compact judgment against one with/without-card rubric."""
import argparse
from pathlib import Path

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native
from . import contrast as c


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for mode in ("route", "evaluate"):
        cmd = sub.add_parser(mode, allow_abbrev=False)
        cmd.add_argument("--call-order", choices=("baseline-first", "contrastive-first"), default="baseline-first")
        for key in ["corpus", "enrollment", "links", "experiment"] + (["gold"] if mode == "evaluate" else []):
            cmd.add_argument("--" + key, type=Path, required=True)
            cmd.add_argument("--" + key + "-sha256", required=True)
    args = p.parse_args(argv)
    try:
        consumers = r.load_enrollment(args.enrollment, args.enrollment_sha256, args.corpus_sha256)
        corpus = r.load_corpus(args.corpus, args.corpus_sha256)
        seeds, arcs = selection.load_links(args.links, args.links_sha256, corpus, consumers,
                                           args.corpus_sha256, args.enrollment_sha256)
        arm, model = native.load_experiment(args.experiment, args.experiment_sha256, args.corpus_sha256,
                                            args.enrollment_sha256, args.links_sha256)
        rows, admitted = c.compare(corpus, consumers, seeds, arcs, arm, model, call_order=args.call_order)
        if args.action == "evaluate":
            c.annotate(rows, admitted, args.gold, args.gold_sha256, args.corpus_sha256, args.enrollment_sha256)
        response = c.output("SHADOW_EVALUATED" if args.action == "evaluate" else "SHADOW_ROUTED", rows, model,
                            call_order=args.call_order)
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        response = c.output("REFUSED")
    print(r.raw_json(response).decode("utf-8"))
    return 2 if response["status"] == "REFUSED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
