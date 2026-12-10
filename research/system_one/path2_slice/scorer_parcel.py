"""Prepare one offline, arm-masked scorer parcel from a neutral operator view.

Operator decision JSON:
  {"action": "continue_review|inspect_record|ask_person|defer",
   "affected_decision": "...", "next_step": "...", "evidence_ids": ["evidence-01"],
   "unresolved_fact": null,
   "answer_branches": ["If ..., then ...", "If ..., then ..."]}

"answer_branches" is required only for ask_person; otherwise omit it or use null.
The custodian keeps presentation/assignment linkage, elapsed time, and the
excluded review card outside this parcel. Explicit cue checks are not a proof
of blindness or semantic validity; screen prose before distributing it.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
import re
import sys
import unicodedata

_PRESENTATION = {"case_id", "as_of", "question", "evidence", "review_card"}
_EVIDENCE = {"id", "known_at", "text"}
_OPERATOR = {"action", "affected_decision", "next_step", "evidence_ids", "unresolved_fact"}
_ACTIONS = {"continue_review", "inspect_record", "ask_person", "defer"}
_ALIAS = re.compile(r"evidence-[0-9]{2,}", re.ASCII)
_PROSE_ALIAS = re.compile(r"(?<!\w)evidence-[0-9]+(?!\w)", re.IGNORECASE)
_CASE_ALIAS = re.compile(r"(?<!\w)case-[A-Za-z0-9_-]{24}(?!\w)")
_METHOD_CUE = re.compile(
    r"\b(?:decision[\s_/-]+fork|evidence[\s_/-]+only|"
    r"(?:treatment|control)[\s_-]+arm|"
    r"direct[\s_:/()=-]+(?:arm|mode|method|variant|prompt|reviewer|baseline)|"
    r"(?:arm|mode|method|variant|prompt|reviewer|baseline)[\s_:/()=\"'-]+direct|"
    r"request_variant|response_origin|packet_sha256|supplied[\s_-]+unverified|"
    r"(?:reviewed|written|generated|produced)[\s_-]+by[\s_:()-]+(?:astra|sol)|"
    r"gpt[\s_-]*[0-9](?:\.[0-9]+)*(?:[\s_-]+(?:astra|sol))?|"
    r"[0-9a-f]{64})\b",
    re.IGNORECASE,
)
# An ordinary record can mention its own paper review card. Only operator
# prose can expose whether the trial supplied a card.
_OPERATOR_CARD_CUE = re.compile(r"\b(?:review|advice|advisory|shadow|no)[\s_-]+card\b", re.IGNORECASE)


class ParcelError(ValueError):
    """Input does not meet the scorer parcel boundary."""


def _text(value: object, error: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ParcelError(error)
    return value


def _time(value: object) -> dt.datetime:
    text = _text(value, "expected timezone-aware evidence times")
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError:
        raise ParcelError("expected timezone-aware evidence times") from None
    if parsed.utcoffset() is None:
        raise ParcelError("expected timezone-aware evidence times")
    return parsed


def _normalized(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def _screen(text: str, admitted: set[str], *, operator: bool = False) -> None:
    normalized = _normalized(text)
    if (_METHOD_CUE.search(normalized) or _CASE_ALIAS.search(normalized)
            or (operator and _OPERATOR_CARD_CUE.search(normalized))):
        raise ParcelError("parcel prose contains an explicit assignment or method cue")
    if any(alias.group().casefold() not in admitted for alias in _PROSE_ALIAS.finditer(normalized)):
        raise ParcelError("parcel prose references evidence outside the admitted packet")


def make_scorer_parcel(presentation: object, decision: object) -> dict:
    """Copy only neutral evidence and the operator's allowed decision fields."""
    if not isinstance(presentation, dict) or set(presentation) != _PRESENTATION:
        raise ParcelError("expected one neutral operator presentation")
    if not _CASE_ALIAS.fullmatch(_text(presentation["case_id"], "expected an opaque presentation ID")):
        raise ParcelError("expected an opaque presentation ID")
    if presentation["review_card"] is not None and not isinstance(presentation["review_card"], dict):
        raise ParcelError("expected a review card or null")
    cut = _time(presentation["as_of"])
    question = _text(presentation["question"], "expected a review question")
    rows = presentation["evidence"]
    if not isinstance(rows, list):
        raise ParcelError("expected a neutral evidence list")
    evidence, admitted = [], set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != _EVIDENCE:
            raise ParcelError("unexpected evidence fields")
        alias = _text(row["id"], "expected a neutral evidence ID")
        if not _ALIAS.fullmatch(alias) or alias in admitted:
            raise ParcelError("expected unique neutral evidence IDs")
        if _time(row["known_at"]) > cut:
            raise ParcelError("evidence is later than the review cut")
        admitted.add(alias)
        evidence.append({"id": alias, "known_at": row["known_at"], "text": _text(row["text"], "expected evidence text")})
    for text in [question, *(row["text"] for row in evidence)]:
        _screen(text, admitted)

    if (not isinstance(decision, dict) or not _OPERATOR <= set(decision)
            or set(decision) - _OPERATOR - {"answer_branches"}):
        raise ParcelError("unexpected operator decision fields")
    action = _text(decision["action"], "unknown operator action")
    if action not in _ACTIONS:
        raise ParcelError("unknown operator action")
    affected = _text(decision["affected_decision"], "expected the affected review decision")
    step = _text(decision["next_step"], "expected an operator next step")
    unresolved = decision["unresolved_fact"]
    if unresolved is not None:
        unresolved = _text(unresolved, "expected unresolved fact text or null")
    refs = decision["evidence_ids"]
    if (not isinstance(refs, list)
            or any(not isinstance(ref, str) or ref not in admitted for ref in refs)
            or len(refs) != len(set(refs))):
        raise ParcelError("expected unique references to admitted evidence")
    branches = decision.get("answer_branches")
    if action == "ask_person":
        if not isinstance(branches, list) or len(branches) != 2:
            raise ParcelError("an owner question needs two answer branches")
        branches = [_text(branch, "expected nonempty answer branches") for branch in branches]
        if len({_normalized(branch).strip().casefold() for branch in branches}) != 2:
            raise ParcelError("expected two distinct answer branches")
    elif branches is not None:
        raise ParcelError("answer branches only accompany a question")
    for text in [affected, step, unresolved, *(branches or ())]:
        if text is not None:
            _screen(text, admitted, operator=True)

    return {
        "as_of": presentation["as_of"],
        "question": question,
        "evidence": evidence,
        "operator_decision": {
            "action": action,
            "affected_decision": affected,
            "next_step": step,
            "evidence_ids": list(refs),
            "unresolved_fact": unresolved,
            "answer_branches": branches,
        },
    }


def _object(pairs: list[tuple[str, object]]) -> dict:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ParcelError("duplicate JSON fields")
    return obj


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--presentation", type=Path, required=True, help="one neutral operator presentation")
    parser.add_argument("--decision", type=Path, required=True, help="one structured operator next step")
    args = parser.parse_args(argv)
    try:
        presentation = json.loads(args.presentation.read_text(encoding="utf-8"), object_pairs_hook=_object)
        decision = json.loads(args.decision.read_text(encoding="utf-8"), object_pairs_hook=_object)
        parcel = make_scorer_parcel(presentation, decision)
        output = json.dumps(parcel, ensure_ascii=False, indent=2)
        output.encode("utf-8")  # Reject lone surrogates before emitting anything.
    except ParcelError as exc:
        print(f"scorer-parcel: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError, RecursionError):
        print("scorer-parcel: invalid presentation or decision JSON", file=sys.stderr)
        return 2
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
