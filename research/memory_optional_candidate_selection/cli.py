"""Offline optional retrieval comparison under matching candidate and feed caps."""
import argparse
from pathlib import Path

from ..memory_optional_context import router
from . import selection


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    choices = p.add_subparsers(dest="action", required=True)
    for label in ("route", "evaluate"):
        cmd = choices.add_parser(label, allow_abbrev=False)
        paths = ("corpus", "enrollment", "links", "gold") if label == "evaluate" else ("corpus", "enrollment", "links")
        for path in paths:
            cmd.add_argument("--" + path, type=Path, required=True)
            cmd.add_argument("--" + path + "-sha256", required=True)
    a = p.parse_args(argv)
    try:
        consumers = router.load_enrollment(a.enrollment, a.enrollment_sha256, a.corpus_sha256)
        corpus = router.load_corpus(a.corpus, a.corpus_sha256)
        seeds, arcs = selection.load_links(a.links, a.links_sha256, corpus, consumers,
                                           a.corpus_sha256, a.enrollment_sha256)
        results, admitted = selection.observe(corpus, consumers, seeds, arcs)
        if a.action == "evaluate":
            selection.annotate(results, admitted, a.gold, a.gold_sha256, a.corpus_sha256, a.enrollment_sha256)
        output = selection.result("SHADOW_EVALUATED" if a.action == "evaluate" else "SHADOW_ROUTED", results)
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        output = selection.result("REFUSED")
    print(router.raw_json(output).decode("utf-8"))
    return 2 if output["status"] == "REFUSED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
