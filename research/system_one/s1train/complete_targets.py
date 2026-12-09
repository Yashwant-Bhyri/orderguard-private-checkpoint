"""Opt-in, read-only admission for finite JSON-object answers; imports no model/optimizer modules."""
from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from pathlib import Path

# One actual offline tokenizer/template pair has been tested, not every Qwen model or a matching directory name.
PROFILE = "Qwen2.5-32B-Instruct@5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd"
FILES = {"tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
         "tokenizer_config.json": "5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583"}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class ContractError(ValueError):
    pass


def finite_json(text):
    def no_duplicates(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError("duplicate field")
            out[k] = v
        return out
    def finite_float(s):
        n = float(s)
        if not math.isfinite(n):
            raise ValueError("non-finite number")
        return n
    return json.loads(text, object_pairs_hook=no_duplicates, parse_float=finite_float, parse_constant=finite_float)


class OfflineTokenizer:
    """Narrow adapter for the enrolled three-role, no-tools chat template. Requires local tokenizer packages."""
    def __init__(self, directory):
        directory = Path(directory)
        try:
            files = {n: (directory / n).read_bytes() for n in FILES}
        except OSError:
            raise ContractError("unknown_tokenizer_contract") from None
        if any(digest(files[n]) != pin for n, pin in FILES.items()):
            raise ContractError("unknown_tokenizer_contract")
        try:
            from jinja2.sandbox import ImmutableSandboxedEnvironment
            from tokenizers import Tokenizer
        except ImportError:
            raise ContractError("offline_tokenizer_dependencies_missing") from None
        conf = json.loads(files["tokenizer_config.json"])
        self.eos_token = conf["eos_token"]
        self.impl = Tokenizer.from_str(files["tokenizer.json"].decode("utf8"))
        self.eos_token_id = self.impl.token_to_id(self.eos_token)
        self.template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(conf["chat_template"])

    def apply_chat_template(self, messages, *, tokenize, add_generation_prompt, enable_thinking):
        if tokenize or not add_generation_prompt or enable_thinking:
            raise ContractError("unknown_template_call")
        return self.template.render(messages=messages, add_generation_prompt=True, enable_thinking=False, tools=None)

    def __call__(self, text, *, add_special_tokens=False):
        return {"input_ids": self.impl.encode(text, add_special_tokens=add_special_tokens).ids}

    def decode(self, ids):
        return self.impl.decode(ids, skip_special_tokens=False)


def _valid_unicode(s):
    try:
        s.encode("utf-8"); return True
    except UnicodeError:
        return False


def validate(row):
    if not isinstance(row, dict) or not isinstance(row.get("messages"), list):
        raise ContractError("invalid_messages")
    m = row["messages"]
    if len(m) < 2 or not all(isinstance(x, dict) and set(x) == {"role", "content"} and isinstance(x["content"], str) for x in m):
        raise ContractError("invalid_messages")
    if any(not _valid_unicode(x["content"]) for x in m):
        raise ContractError("invalid_unicode")
    roles = [x["role"] for x in m]
    tail = roles[1:] if roles[0] == "system" else roles
    if not tail or len(tail) % 2 or tail != ["user", "assistant"] * (len(tail)//2):
        raise ContractError("invalid_messages")
    try:
        if not isinstance(finite_json(m[-1]["content"]), dict):
            raise ValueError("expected a JSON object")
    except (ValueError, RecursionError):
        raise ContractError("invalid_assistant_json_object") from None
    return m


def analyze(encode, tok, messages, max_len):
    # encode is the actual train_lora.encode, not a different loss mask. No target token is silently discarded.
    prompt = tok.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    target = messages[-1]["content"]
    prefix = tok(prompt, add_special_tokens=False)["input_ids"]
    full = tok(prompt + target + tok.eos_token, add_special_tokens=False)["input_ids"]
    ids, labels = encode(tok, messages, max_len)
    kept = [y for y in labels if y != -100]
    stats = {"complete_tokens": len(full), "target_tokens_required": len(full)-len(prefix), "target_tokens_present": len(kept)}
    reason = None
    if full[:len(prefix)] != prefix:
        reason = "prompt_target_boundary_mismatch"
    elif len(full) > max_len:
        reason = "over_limit_partial_target" if kept else "over_limit_no_target"
    elif ids != full or labels != [-100]*len(prefix) + full[len(prefix):]:
        reason = "target_mask_mismatch"
    elif not kept or kept[-1] != tok.eos_token_id or tok.decode(kept) != target + tok.eos_token:
        reason = "incomplete_exact_answer_or_eos"
    return reason, stats, (ids, labels)


def preflight(data_path, base, max_len, encode, expected_sha256=None):
    kept = []; decisions = []; reason_counts = Counter()
    report = {"schema":"s1train.complete-json-admission/v1", "profile":PROFILE, "max_len":max_len, "rows":0, "kept":0,
              "dropped":0, "dataset_error":None, "decisions":decisions, "by_reason":{}}
    if type(max_len) is not int or max_len < 1:
        report["dataset_error"] = "invalid_max_len"; return report, kept
    try:
        data = Path(data_path).read_bytes()
    except OSError:
        report["dataset_error"] = "unreadable_dataset"; return report, kept
    report["data_sha256"] = digest(data)
    if expected_sha256 is not None and expected_sha256 != report["data_sha256"]:
        report["dataset_error"] = "dataset_digest_mismatch"; return report, kept
    lines = [(i,s) for i,s in enumerate(data.splitlines(),1) if s.strip()]
    report["rows"] = len(lines)
    if not lines:
        report["dataset_error"] = "empty_dataset"; return report, kept
    try:
        tok = OfflineTokenizer(base)
    except ContractError as exc:
        report.update(dataset_error=str(exc), dropped=len(lines), by_reason={str(exc):len(lines)})
        return report, kept
    for line_no, raw in lines:
        reason = None; stats = {}
        try:
            row = finite_json(raw.decode("utf8"))
        except (ValueError, UnicodeError, RecursionError):
            reason = "invalid_dataset_json"
        if not reason:
            try:
                messages = validate(row)
                reason, stats, pair = analyze(encode, tok, messages, max_len)
            except ContractError as exc:
                reason = str(exc)
            except UnicodeError:
                reason = "invalid_unicode"
            if reason is None:
                # Keep the snapshot actually validated; never reopen a possibly replaced dataset to train.
                kept.append((messages, pair))
        verdict = reason or "complete_exact_answer_and_eos"
        reason_counts[verdict] += 1
        decisions.append(dict(line=line_no, decision="drop" if reason else "keep", reason=verdict, **stats))
    report.update(kept=len(kept), dropped=len(lines)-len(kept), by_reason=dict(reason_counts))
    return report, kept
