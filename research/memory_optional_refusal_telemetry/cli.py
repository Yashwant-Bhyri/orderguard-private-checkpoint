"""Report aggregate compact-parser outcomes for pinned synthetic attempts, offline."""
import argparse
from pathlib import Path

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import ranking as native
from . import telemetry as t


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    report = sub.add_parser("report", allow_abbrev=False)
    for key in ("corpus", "enrollment", "links", "experiment", "attempts"):
        report.add_argument("--" + key, type=Path, required=True)
        report.add_argument("--" + key + "-sha256", required=True)
    args = p.parse_args(argv)
    try:
        consumers = r.load_enrollment(args.enrollment, args.enrollment_sha256, args.corpus_sha256)
        corpus = r.load_corpus(args.corpus, args.corpus_sha256)
        seeds, arcs = selection.load_links(args.links, args.links_sha256, corpus, consumers,
                                           args.corpus_sha256, args.enrollment_sha256)
        arm, model = native.load_experiment(args.experiment, args.experiment_sha256, args.corpus_sha256,
                                            args.enrollment_sha256, args.links_sha256)
        if model is not None:
            raise r.Refused("synthetic replay requires a disabled model")
        pins = {f"{k}_sha256": getattr(args, f"{k}_sha256")
                for k in ("corpus", "enrollment", "links", "experiment")}
        attempts = t.load_attempts(args.attempts, args.attempts_sha256, pins, consumers)
        response = t.output(t.summarize(corpus, consumers, seeds, arcs, arm, attempts))
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        response = t.output()
    print(r.raw_json(response).decode("utf-8"))
    return 2 if response["status"] == "REFUSED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
