"""Read pinned synthetic files and compare optional context strategies in shadow."""
import argparse
from pathlib import Path

from . import router


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for label in ("route", "evaluate"):
        cmd = sub.add_parser(label, allow_abbrev=False)
        cmd.add_argument("--corpus", type=Path, required=True)
        cmd.add_argument("--corpus-sha256", required=True)
        cmd.add_argument("--enrollment", type=Path, required=True)
        cmd.add_argument("--enrollment-sha256", required=True)
        if label == "evaluate":
            cmd.add_argument("--gold", type=Path, required=True)
            cmd.add_argument("--gold-sha256", required=True)
    a = p.parse_args(argv)
    try:
        consumers = router.load_enrollment(a.enrollment, a.enrollment_sha256, a.corpus_sha256)
        corpus = router.load_corpus(a.corpus, a.corpus_sha256)
        outcomes, admitted = router.route(corpus, consumers)
        if a.action == "evaluate":
            router.annotate(outcomes, admitted, a.gold, a.gold_sha256, a.corpus_sha256, a.enrollment_sha256)
        output = router.result("SHADOW_EVALUATED" if a.action == "evaluate" else "SHADOW_ROUTED", outcomes)
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        output = router.result("REFUSED")
    print(router.raw_json(output).decode("utf-8"))
    return 2 if output["status"] == "REFUSED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
