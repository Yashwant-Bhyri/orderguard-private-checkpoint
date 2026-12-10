"""Print exact scoped evidence at the enrolled, committed writer frontier."""

import argparse
import json
import os
import sys
import unicodedata

from .current_evidence import ID, Enrollment, current_result

# argparse owns 2 for invalid invocation. Keep publication lag independently
# scriptable and preserve reason strings for other reader outcomes.
EXIT_UNAVAILABLE = 3
EXIT_EVIDENCE_GAP = 4
EXIT_PUBLICATION_LAG = 5
EVIDENCE_GAPS = frozenset({
    "AMBIGUOUS_EVIDENCE", "DEPENDENCY_CYCLE", "MISSING_EVIDENCE", "NOT_YET_KNOWN",
    "OUTSIDE_VALIDITY", "SUPERSEDED",
})


def terminal_quote(text: str) -> str:
    """A single reversible JSON string; no raw terminal or bidi controls."""
    json_string = json.dumps(text, ensure_ascii=False)
    parts = []
    for char in json_string:
        category = unicodedata.category(char)
        parts.append(json.dumps(char, ensure_ascii=True)[1:-1]
                     if category.startswith("C") or category in {"Zl", "Zp"} else char)
    return "".join(parts)


def claim_key(value: str) -> str:
    if not ID.fullmatch(value):
        raise argparse.ArgumentTypeError("expected a Memory claim key (1–128 letters, digits or _ . / : -)")
    return value


def effective_tick(value: str) -> int:
    try:
        tick = int(value, 10)
    except ValueError:
        tick = -1
    if not 0 <= tick < 2**63:
        raise argparse.ArgumentTypeError("expected an integer from 0 to 9223372036854775807")
    return tick


def metadata(args, result: dict) -> list[str]:
    lines = [f"Claim: {args.claim}", f"Effective tick: {args.valid_at}"]
    if "scope" in result:
        lines.append(f"Scope: {result['scope']}")
        lines.append(f"Writer stream: {result['stream']}")
    frontier = result.get("sampled_writer_frontier")
    lines.append(
        f"Sampled writer frontier: {frontier['sequence']} (SHA-256 {frontier['head_sha256']})"
        if frontier is not None else "Sampled writer frontier: unavailable"
    )
    return lines


class BriefingParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        # argparse's diagnostics can include unknown user-supplied argv verbatim.
        self.exit(2, "Invalid arguments. Use --help for usage.\n")


def main(argv: list[str] | None = None) -> int:
    parser = BriefingParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--claim", required=True, type=claim_key, help="one declared Memory claim key")
    parser.add_argument("--valid-at", required=True, type=effective_tick, metavar="T",
                        help="effective tick in this enrollment (not wall time)")
    args = parser.parse_args(argv)
    enrollment = Enrollment.from_environment(os.environ)
    result = enrollment.read(args.claim, args.valid_at) if enrollment else current_result("ENROLLMENT_UNAVAILABLE")
    status = result["status"]
    lines = metadata(args, result)
    if status != "EVIDENCE_RESOLVED":
        if status == "PUBLICATION_LAG":
            lines.append("The writer is ahead of the evidence publication. Retry after the projector catches up.")
        print("\n".join([f"Evidence unavailable: {status}", *lines]), file=sys.stderr)
        if status == "PUBLICATION_LAG":
            return EXIT_PUBLICATION_LAG
        if status in EVIDENCE_GAPS:
            return EXIT_EVIDENCE_GAP
        return EXIT_UNAVAILABLE

    lines = ["Evidence resolved at sampled writer frontier", *lines,
             "Source data only. Not live truth or action authority. Span offsets refer to original UTF-8 bytes."]
    for proof in result["evidence"]["proofs"]:
        lines.extend([
            "",
            f"Proof: {proof['key']} revision {proof['revision']}",
            f"Source: {proof['source_id']} field {proof['source_field']} bytes [{proof['start']}, {proof['end']})",
            f"Span SHA-256: {proof['span_sha256']}",
            f"Quote: {terminal_quote(proof['quote'])}",
        ])
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
