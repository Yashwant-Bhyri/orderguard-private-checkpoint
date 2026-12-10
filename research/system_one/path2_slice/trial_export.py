"""Export one offline Path 2 reader presentation from local synthetic inputs.

The coordinator supplies one source case and (for an advice arm) one rendered
purpose-shadow card and its expected variant. Output labels are random per
export; neither the assignment nor a reverse map is written. This does not
assign readers, attest model provenance, or guarantee that a reader cannot
infer an intervention from its content. A steward must screen the prose for
unrecognized identifiers and implicit cues before distribution.
"""
from __future__ import annotations

import argparse
from collections.abc import Iterator
import json
from pathlib import Path
import re
import secrets
import sys

from orderguard_review.purpose_shadow import VARIANTS, make_request, review_card

_ADVICE_FIELDS = ("disposition", "readings", "citations", "uncertainty", "follow_up")
_CARD_FIELDS = set(_ADVICE_FIELDS) | {
    "authority", "available", "packet_sha256", "request_variant", "response_origin",
}
# Explicit method metadata in prose is a leak even if its JSON keys are gone.
# Bare "direct" is ordinary English; fail on it next to a method/author cue.
_METHOD_LABEL = re.compile(
    r"\b(?:decision[\s_/-]+fork|request_variant|response_origin|packet_sha256|"
    r"supplied[\s_-]+unverified|evidence[\s_-]+only|"
    r"direct[\s_:=\"'()/.-]+(?:arm|mode|method|variant|prompt|reviewer|baseline)|"
    r"(?:arm|mode|method|variant|prompt|reviewer|baseline)[\s_:=\"'()/.-]+direct|"
    r"(?:reviewed|generated|authored)[\s_-]+by[\s_:=\"'()/-]+(?:astra|sol)|"
    r"gpt[\s_-]+\d(?:\.\d+)?)\b",
    re.IGNORECASE,
)
_DIGEST_LABEL = re.compile(r"[a-f0-9]{64}", re.IGNORECASE)


class ExportError(ValueError):
    """Input cannot be exported without breaking the trial boundary."""


def _strings(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from _strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from _strings(child)


def _tokens(identifiers: list[str]) -> re.Pattern[str] | None:
    identifiers = sorted(set(identifiers), key=lambda ident: (-len(ident), ident))
    if not identifiers:
        return None
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, identifiers)) + r")(?!\w)", re.IGNORECASE)


def _reject_labels(value: object, source_labels: re.Pattern[str] | None) -> None:
    for item in _strings(value):
        if (_DIGEST_LABEL.search(item)
                or (source_labels and source_labels.search(item))
                or _METHOD_LABEL.search(item)):
            raise ExportError("presentation text contains an assignment label")


def _neutralize_references(
    advice: dict, aliases: dict[str, str], source_refs: re.Pattern[str] | None
) -> dict:
    def replace(match: re.Match[str]) -> str:
        alias = aliases.get(match.group().casefold())
        if not alias:
            raise ExportError("review prose references evidence outside the admitted packet")
        return alias

    def prose(text: str) -> str:
        return source_refs.sub(replace, text) if source_refs else text

    return {
        "disposition": advice["disposition"],
        "readings": [prose(item) for item in advice["readings"]],
        "citations": [
            {"evidence_id": aliases[item["evidence_id"].casefold()], "quote": item["quote"]}
            for item in advice["citations"]
        ],
        "uncertainty": prose(advice["uncertainty"]),
        "follow_up": prose(advice["follow_up"]) if advice["follow_up"] is not None else None,
    }


def export_presentation(
    document: dict, case_id: str, *, card: dict | None = None, expected_variant: str | None = None
) -> dict:
    """Create an anonymous presentation; reject unbound, stale or malformed cards."""
    cases = document["cases"]
    if not isinstance(cases, list):
        raise ExportError("expected a case list")
    ids = [case["id"] for case in cases]
    if (any(not isinstance(ident, str) or not ident.strip() for ident in ids)
            or len(ids) != len(set(ids))):
        raise ExportError("expected unique nonempty source case IDs")
    matches = [case for case in cases if case["id"] == case_id]
    if len(matches) != 1:
        raise ExportError("expected one matching source case")
    if (card is None) != (expected_variant is None):
        raise ExportError("a card and its expected variant must be supplied together")
    if expected_variant is not None and expected_variant not in VARIANTS:
        raise ExportError("unknown expected variant")

    request = make_request(matches[0], expected_variant or "direct")
    digest = request["packet_sha256"]
    packet = request["packet"]
    original_refs = [item["id"] for case in cases for item in case["evidence"]]
    if any(not isinstance(ident, str) or not ident.strip() for ident in original_refs):
        raise ExportError("expected nonempty source evidence IDs")
    refs = _tokens(original_refs)
    labels = _tokens(ids + original_refs)
    presentation_evidence = []
    aliases: dict[str, str] = {}
    for index, item in enumerate(packet["evidence"], 1):
        key = item["id"].casefold()
        alias = f"evidence-{index:02d}"
        if key in aliases or (labels and labels.search(alias)):
            raise ExportError("cannot safely assign distinct evidence aliases")
        aliases[key] = alias
        presentation_evidence.append({**item, "id": alias})
    presentation = {
        "as_of": packet["as_of"], "question": packet["question"], "evidence": presentation_evidence,
    }
    _reject_labels(presentation, labels)
    advice = None
    if card is not None:
        if not isinstance(card, dict) or set(card) != _CARD_FIELDS:
            raise ExportError("expected one rendered purpose-shadow card")
        if (
            card["packet_sha256"] != digest
            or card["request_variant"] != expected_variant
            or card["response_origin"] != "supplied_unverified"
            or card["authority"] != "advisory_only"
            or card["available"] is not True
        ):
            raise ExportError("card does not match the expected provenance or admitted packet")
        supplied = {key: card[key] for key in _ADVICE_FIELDS}
        validated = review_card(request, supplied)
        advice = _neutralize_references(validated, aliases, refs)
        _reject_labels(advice, labels)
    return {"case_id": "case-" + secrets.token_urlsafe(18), **presentation, "review_card": advice}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True, help="local synthetic case document")
    parser.add_argument("--case-id", required=True, help="source ID, never printed in the export")
    parser.add_argument("--card", type=Path, help="optional local rendered purpose-shadow card")
    parser.add_argument("--expect-variant", choices=tuple(VARIANTS), help="private expected card variant")
    args = parser.parse_args(argv)
    if bool(args.card) != bool(args.expect_variant):
        parser.error("--card and --expect-variant must be supplied together")
    try:
        document = json.loads(args.cases.read_text(encoding="utf-8"))
        card = json.loads(args.card.read_text(encoding="utf-8")) if args.card else None
        output = export_presentation(document, args.case_id, card=card, expected_variant=args.expect_variant)
    except ExportError as e:
        print(f"trial-export: {e}", file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        # Keep untrusted filenames and values out of stderr as well as stdout.
        print("trial-export: invalid case or review card", file=sys.stderr)
        return 2
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
