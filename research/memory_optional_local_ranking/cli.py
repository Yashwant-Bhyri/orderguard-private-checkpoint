"""Evaluate offline heuristic and opt-in local model under one candidate cap."""
import argparse
from pathlib import Path

from ..memory_optional_candidate_selection import selection
from ..memory_optional_context import router as r
from . import ranking


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for mode in ("route", "evaluate"):
        cmd = sub.add_parser(mode, allow_abbrev=False)
        names = ["corpus", "enrollment", "links", "experiment"] + (["gold"] if mode == "evaluate" else [])
        for name in names:
            cmd.add_argument("--" + name, type=Path, required=True)
            cmd.add_argument("--" + name + "-sha256", required=True)
    a = p.parse_args(argv)
    try:
        consumers = r.load_enrollment(a.enrollment, a.enrollment_sha256, a.corpus_sha256)
        corpus = r.load_corpus(a.corpus, a.corpus_sha256)
        seeds, arcs = selection.load_links(a.links, a.links_sha256, corpus, consumers,
                                           a.corpus_sha256, a.enrollment_sha256)
        arm, model = ranking.load_experiment(a.experiment, a.experiment_sha256, a.corpus_sha256,
                                             a.enrollment_sha256, a.links_sha256)
        results, admitted = ranking.evaluate(corpus, consumers, seeds, arcs, arm, model)
        if a.action == "evaluate":
            ranking.annotate(results, admitted, a.gold, a.gold_sha256, a.corpus_sha256, a.enrollment_sha256)
        output = ranking.output("SHADOW_EVALUATED" if a.action == "evaluate" else "SHADOW_ROUTED", results, model)
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        output = ranking.output("REFUSED")
    print(r.raw_json(output).decode("utf-8"))
    return 2 if output["status"] == "REFUSED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
