"""Presence-aware scoring for yes/no and PASS/FAIL supervision. Pure, no model access."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict

SCHEMA = "og.binary-generation-score/v2"
POLARITY = {"yes": True, "fail": True, "no": False, "pass": False}
TAG = re.compile(r"<answer>\s*([^<>]*?)\s*</answer>", re.I)
TAG_MARK = re.compile(r"</?answer\b", re.I)
LINE = re.compile(r"^(?:\*\*Answer:\*\*|Answer:)\s*(.*)$", re.I)
TOKEN = re.compile(r"(?:(yes|no|pass|fail)|\*\*(yes|no|pass|fail)\*\*)[.!]?", re.I)


UNASSIGNABLE_JSON = object()


def load_binary_outputs(path):
    """Do not fabricate an ID for bad JSON or discard well-formed neighboring lines."""
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("ambiguous duplicate field")
            obj[key] = value
        return obj

    def nonfinite(_):
        raise ValueError("non-finite JSON number")

    records = []
    with path.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                try:
                    records.append(json.loads(line, object_pairs_hook=unique, parse_constant=nonfinite))
                except ValueError:
                    records.append(UNASSIGNABLE_JSON)
    return records


def _line_marker(line):
    if line.startswith("**") and line.endswith("**") and not line.lower().startswith("**answer:**"):
        line = line[2:-2].strip()
    return LINE.fullmatch(line)


def _token(s):
    m = TOKEN.fullmatch(s.strip())
    return None if m is None else POLARITY[(m[1] or m[2]).lower()]


def binary_answer(text):
    """Require a deliberate final answer, not a word mentioned in free prose. Never default to a class."""
    tags = list(TAG.finditer(text))
    if len(TAG_MARK.findall(text)) != 2 * len(tags):
        return None, "malformed_answer"
    declarations = [_token(m[1]) for m in tags]
    # Replace tags with blank lines so their bodies cannot be counted twice. The masked text
    # is only for discovering other explicit answers, not for ranking or picking the last vote.
    outside = TAG.sub("\n", text)
    for line in outside.splitlines():
        line = line.strip()
        m = _line_marker(line)
        if m:
            declarations.append(_token(m[1]))
        elif _token(line) is not None:
            declarations.append(_token(line))
    if None in declarations:
        return None, "malformed_answer"
    if len(set(declarations)) > 1:
        return None, "conflicting_answers"
    if tags and not text[tags[-1].end():].strip():
        final = _token(tags[-1][1])
    else:
        lines = text.strip().splitlines()
        last = lines[-1].strip() if lines else ""
        marker = _line_marker(last)
        final = _token(marker[1] if marker else last)
    return (None, "malformed_answer") if final is None else (final, "valid")


def _primary(record):
    samples = record.get("texts")
    if not isinstance(samples, list) or not samples or not isinstance(samples[0], str):
        return None
    return samples[0]


def _duplicate_status(submitted):
    primaries = {_primary(o) for o in submitted}
    if len(primaries) == 1:
        return "duplicate_primary"
    answers = {binary_answer(t)[0] if t is not None else None for t in primaries}
    if True in answers and False in answers:
        return "conflicting_records"
    return "duplicate_unresolved" if None in answers else "duplicate_agreeing_answers"


def _empty_group():
    return {"expected": 0, "with_record": 0, "valid": 0, "correct": 0, "incorrect": 0}


def _percent(n, d):
    return round(100 * n / d, 1) if d else None


def score_binary(items, outs, *, interval):
    wanted = {}
    for row in items:
        i = row.get("id") if isinstance(row, dict) else None
        if (not isinstance(i, str) or not i.strip() or i in wanted or row.get("kind") != "yesno"
                or type(row.get("gold")) is not bool):
            raise ValueError("binary reference requires unique nonempty string IDs, kind=yesno, and Boolean gold")
        wanted[i] = row["gold"]
    records = defaultdict(list)
    unknown_id = unbound = unreadable = other_samples = 0
    for row in outs:
        if row is UNASSIGNABLE_JSON:
            unreadable += 1
            continue
        i = row.get("id") if isinstance(row, dict) else None
        if not isinstance(i, str) or not i.strip():
            unbound += 1
        elif i not in wanted:
            unknown_id += 1
        else:
            records[i].append(row)
            if isinstance(row.get("texts"), list):
                other_samples += max(0, len(row["texts"]) - 1)
    by_class = {"positive": _empty_group(), "negative": _empty_group()}
    reasons = Counter()
    tp = fp = tn = fn = 0
    for i, gold in wanted.items():
        group = by_class["positive" if gold else "negative"]
        group["expected"] += 1
        submitted = records.get(i, [])
        group["with_record"] += bool(submitted)
        if not submitted:
            reasons["no_record"] += 1
            continue
        if len(submitted) > 1:
            # Even identical completions do not make two records one. No ordering resolves a duplicated identity.
            reasons[_duplicate_status(submitted)] += 1
            continue
        t = _primary(submitted[0])
        if t is None:
            reasons["malformed_record"] += 1
            continue
        pred, reason = binary_answer(t)
        if pred is None:
            reasons[reason] += 1
            continue
        group["valid"] += 1
        group["correct" if pred == gold else "incorrect"] += 1
        tp += int(pred and gold)
        tn += int(not pred and not gold)
        fp += int(pred and not gold)
        fn += int(not pred and gold)
    total = {k: sum(g[k] for g in by_class.values()) for k in _empty_group()}
    k, n = total["correct"], total["valid"]
    np, nn = tp + fn, tn + fp
    return {"schema": SCHEMA, "n": n, "acc": _percent(k, n), "ci": interval(k, n) if n else None,
            "bal_acc": round(50 * (tp / np + tn / nn), 1) if np and nn else None,
            "recall": _percent(tp, np), "false_flag": _percent(fp, nn), "f1": _percent(2*tp, 2*tp+fp+fn),
            "coverage": {"overall": total, **by_class},
            "confusion": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
            "unscored_expected": dict(sorted(reasons.items())),
            "output_records": {"received": len(outs), "unknown_id": unknown_id, "unattributable": unbound,
                               "invalid_or_ambiguous_json": unreadable,
                               "additional_samples_not_scored_on_expected_ids": other_samples},
            "sample_policy": "first sample from a unique ID; no fallback to later samples"}
