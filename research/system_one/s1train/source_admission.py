"""Optional pre-model source eligibility; one independently enrolled, single-source T17-shaped batch.

No signed identity, network, weight loading or legal inference. This is not a converter.
"""
from __future__ import annotations

import hashlib
import importlib
from pathlib import Path
import re
import sys

if __package__:
    from .complete_targets import finite_json
else:
    from complete_targets import finite_json


class Reject(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise Reject(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def is_pin(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def read(path):
    try:
        return path.read_bytes()
    except OSError:
        raise Reject("missing_or_unreadable_" + path.name) from None


def obj(raw):
    return finite_json(raw.decode("utf-8"))


def rows(raw):
    # Hash exact UTF-8 row payload, including an optional CR; LF is the only separator.
    # Blank lines inside a source-controlled export are not ambiguous row numbers.
    lines = raw.split(b"\n")
    if lines and not lines[-1]:
        lines.pop()
    require(lines and all(line.strip() for line in lines), "empty_or_blank_row")
    return lines


def native_source(source_id, wanted_pin):
    system = Path(__file__).resolve().parents[1]
    file = system / "work/T17/t17/registry.py"
    require(is_pin(wanted_pin) and digest(read(file)) == wanted_pin, "source_registry_mismatch")
    sys.path.insert(0, str(system))
    try:
        registry = importlib.import_module("work.T17.t17.registry")
    finally:
        sys.path.pop(0)
    require(Path(registry.__file__).resolve() == file, "source_registry_mismatch")
    return registry.BY_ID.get(source_id)


def check(data_path, directory, expected_pin, expected_data_pin=None):
    """Refuse the *batch* on first failure. Not a partial-row quarantine or an issuer authenticator."""
    public = {"schema": "s1train.source-admission/v1", "status": "rejected",
              "rows_admitted": 0, "reason": None, "source_manifest_sha256": None}
    try:
        require(is_pin(expected_pin), "independent_source_manifest_pin_required")
        directory = Path(directory)
        manifest_path = directory / "manifest.json" if directory.is_dir() else directory
        directory = manifest_path.parent
        raw = read(manifest_path)
        public["source_manifest_sha256"] = digest(raw)
        require(public["source_manifest_sha256"] == expected_pin, "source_manifest_digest_mismatch")
        m = obj(raw)
        require(isinstance(m, dict) and m.get("schema") == "s1train.t17-source-enrollment/v1", "unknown_manifest_schema")
        require(isinstance(m.get("issuer"), str) and m["issuer"].strip(), "issuer_missing")
        require(is_pin(m.get("transform_sha256")), "transform_pin_missing")
        require(digest(read(directory / "transform.txt")) == m["transform_sha256"], "transform_digest_mismatch")
        sid = m["source_id"]
        require(isinstance(sid, str) and sid, "source_id_missing")
        native = native_source(sid, m["registry_sha256"])
        require(native is not None and native.allows_training, "registry_not_train_eligible")
        index = read(directory / "source_index.json")
        require(digest(index) == m["source_index_sha256"], "source_index_digest_mismatch")
        entry = obj(index)["manifest"].get(sid)
        require(isinstance(entry, dict) and entry.get("usage_class") == "train" and entry.get("status") == "available"
                and entry.get("training_allowed") is True, "source_index_not_train_eligible")
        refs = m["rows"]
        require(isinstance(refs, list) and refs and all(isinstance(r, dict) for r in refs), "missing_row_lineage")
        require(all(r.get("split") == "train" for r in refs), "nontraining_or_unknown_split")
        require(all(isinstance(r.get("group"), str) and r["group"].strip() for r in refs), "group_missing")
        # Check policy before opening case/label bytes. Inputs have fixed names; no manifest-supplied paths/URLs.
        data = read(Path(data_path))
        data_pin = digest(data)
        require(data_pin == m["data_sha256"] and (expected_data_pin is None or expected_data_pin == data_pin),
                "export_digest_mismatch")
        exports = rows(data)
        require(len(exports) == len(refs), "export_lineage_coverage_mismatch")
        require(len(set(exports)) == len(exports), "ambiguous_duplicate_export")
        parents = {}
        for name in ("cases", "labels"):
            raw = read(directory / (name + ".jsonl"))
            require(digest(raw) == m[name + "_sha256"], name + "_file_digest_mismatch")
            table = {}
            for line in rows(raw):
                p = obj(line)
                cid = p["case_id"]
                require(isinstance(cid, str) and cid.startswith(sid + ":") and len(cid) > len(sid)+1,
                        "parent_scope_mismatch")
                require(cid not in table, "duplicate_parent")
                actual_sid = p["provenance"]["public_source"] if name == "cases" else p["source_id"]
                require(actual_sid == sid, "parent_scope_mismatch")
                table[cid] = (digest(line), p)
            parents[name] = table
        seen = set()
        for number, (line, ref) in enumerate(zip(exports, refs), 1):
            cid = ref["case_id"]
            require(type(ref["row"]) is int and ref["row"] == number and ref["export_line_sha256"] == digest(line),
                    "export_line_binding_mismatch")
            require(cid not in seen and all(cid in table for table in parents.values()), "missing_or_duplicate_parent_join")
            seen.add(cid)
            csh, c = parents["cases"][cid]
            lsh, label = parents["labels"][cid]
            require(ref["case_line_sha256"] == csh and ref["label_line_sha256"] == lsh, "parent_line_digest_mismatch")
            require(c["episode_key"] == ref["group"], "group_binding_mismatch")
            require("owner_endorsement" in label and label["owner_endorsement"] is None, "unsupported_public_label_scope")
        require(all(set(table) == seen for table in parents.values()), "parent_export_coverage_mismatch")
        public.update(status="eligible_under_pinned_enrollment", rows_admitted=len(refs), data_sha256=data_pin,
                      source_id=sid, source_class="train", split="train", issuer=m["issuer"], transform_sha256=m["transform_sha256"])
    except Reject as exc:
        public["reason"] = str(exc)
    except (KeyError, TypeError, ValueError, UnicodeError, RecursionError, AttributeError):
        public["reason"] = "invalid_or_incomplete_source_metadata"
    return public
