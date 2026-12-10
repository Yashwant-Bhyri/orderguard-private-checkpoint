"""Synthetic-only, read-only handoff from a captured Memory read.

The caller is a trusted test observer. Pins are reviewed independently of the
observed result. Matching raw bytes, source digest and declared dependency
closure do not authenticate a speaker, attest native order history, prove
semantic sufficiency, or enable actions. The wire envelope intentionally carries
no transport, issuer, delivery, or authentication assertions.
"""

import hashlib
import json
import re

SCHEMA = "orderguard.joined-evidence/v1"
CURRENT = "orderguard.memory.current-evidence/v1"
BUNDLE = "orderguard.memory.evidence-bundle/v1"
TOKEN = re.compile(r"[A-Za-z0-9_./:-]{1,128}")
HEX = re.compile(r"[a-f0-9]{64}")
MAX_SOURCE = 128 * 1024
MAX_CLOSURE = 24
MAX_QUOTE = 4096
MAX_BUNDLE = 32768
DESCRIPTOR = ("revision", "source_id", "source_sha256", "start", "end", "span_sha256",
              "known_from", "valid_from", "valid_until", "dependencies")
INCOMPLETE = {
    "ENROLLMENT_UNAVAILABLE", "PUBLICATION_UNAVAILABLE", "PUBLICATION_LAG",
    "FRONTIER_CHANGED_DURING_READ", "WRITER_UNAVAILABLE", "EXPORT_UNAVAILABLE",
    "MISSING_EVIDENCE", "NOT_YET_KNOWN", "OUTSIDE_VALIDITY", "COVERAGE_GAP",
    "INCOMPLETE", "NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED", "RESOURCE_LIMIT",
}


class InvalidPin(ValueError):
    """Trusted request/policy missing or inconsistent; do not emit an envelope."""


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def _shape(value, *keys):
    return type(value) is dict and value.keys() == set(keys)


def _token(value):
    return type(value) is str and TOKEN.fullmatch(value) is not None


def _digest(value):
    return type(value) is str and HEX.fullmatch(value) is not None


def _tick(value):
    return type(value) is int and 0 <= value < 2**63


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _pin_request(pin):
    if not _shape(pin, "scope", "stream", "valid_at", "frontier", "snapshot_sha256", "catalog_sha256",
                  "root", "claims"):
        raise InvalidPin("Expected independently reviewed pin.")
    if not (_token(pin["scope"]) and pin["scope"].startswith("fictional/")
            and _token(pin["stream"]) and _tick(pin["valid_at"])
            and _digest(pin["snapshot_sha256"]) and _digest(pin["catalog_sha256"])):
        raise InvalidPin("Expected synthetic scope, effective tick and export pins.")
    frontier, root, claims = pin["frontier"], pin["root"], pin["claims"]
    if not (_shape(frontier, "sequence", "head_sha256") and _tick(frontier["sequence"])
            and _digest(frontier["head_sha256"]) and _shape(root, "key", "revision")
            and _token(root["key"]) and _token(root["revision"])
            and type(claims) is dict and 0 < len(claims) <= MAX_CLOSURE):
        raise InvalidPin("Expected committed frontier and pinned dependency graph.")
    for key, row in claims.items():
        if not (_token(key) and _shape(row, *DESCRIPTOR)
                and _token(row["revision"]) and _token(row["source_id"])
                and _digest(row["source_sha256"]) and _digest(row["span_sha256"])
                and _tick(row["start"]) and _tick(row["end"])
                and 0 < row["end"] - row["start"] <= MAX_QUOTE and row["end"] <= MAX_SOURCE
                and _tick(row["known_from"]) and row["known_from"] <= frontier["sequence"]
                and _tick(row["valid_from"]) and row["valid_from"] <= pin["valid_at"]
                and (row["valid_until"] is None or (_tick(row["valid_until"]) and pin["valid_at"] < row["valid_until"]))
                and type(row["dependencies"]) is list and len(row["dependencies"]) <= 12
                and all(_shape(dep, "key", "revision") and _token(dep["key"]) and _token(dep["revision"])
                        for dep in row["dependencies"])
                and len({dep["key"] for dep in row["dependencies"]}) == len(row["dependencies"])):
            raise InvalidPin("Invalid pinned source, interval, or dependency.")
    done, visiting = set(), set()

    def walk(key, revision):
        if key in visiting or key not in claims or claims[key]["revision"] != revision:
            raise InvalidPin("Declared dependency graph is missing, cyclic, or revision-inconsistent.")
        if key in done:
            return
        visiting.add(key)
        for dep in claims[key]["dependencies"]:
            walk(dep["key"], dep["revision"])
        visiting.remove(key)
        done.add(key)

    walk(root["key"], root["revision"])
    if done != set(claims):
        raise InvalidPin("Expected exactly the reviewed closure, not unrelated spans.")
    return {"scope": pin["scope"], "claim_key": root["key"], "valid_at": pin["valid_at"],
            "known_cut": frontier["sequence"], "required_keys": sorted(done)}


def request_for_pin(pin):
    """Coordinates for the separately enrolled v1 consumer, not a read result."""
    return _pin_request(pin)


def _equal(actual, expected):
    # A Python bool is equal to 0/1. Wire-equivalence must preserve types.
    return canonical_bytes(actual) == canonical_bytes(expected)


def _envelope(request, status, spans=None):
    return {"schema": SCHEMA, "status": status, "request": request,
            "spans": [] if spans is None else spans, "authorizes_action": False}


def export_memory_spans(observation, *, pin, source_bytes):
    """Return sorted v1 envelope; an unreadable or inconsistent cut yields no quotes.

    Pass the actual transport-decoded read (or None if absent), a pinned
    scope/frontier/catalog/closure from the separate reviewed enrollment, and
    opaque source-ID -> original UTF-8 body bytes from that sealed fixture.
    Invalid independent pins raise InvalidPin; they cannot mint even a request.
    """
    request = _pin_request(pin)
    gap = _envelope(request, "UNAVAILABLE")
    contradiction = _envelope(request, "CONTRADICTED")
    if observation is None:
        return gap
    try:
        if (type(observation) is not dict or observation.get("schema") != CURRENT
                or observation.get("authorizes_action") is not False or "evidence" not in observation):
            return contradiction
        for key in ("scope", "stream"):
            if key in observation and observation[key] != pin[key]:
                return contradiction
        if ("sampled_writer_frontier" in observation
                and not _equal(observation["sampled_writer_frontier"], pin["frontier"])):
            return contradiction
        status, bundle = observation.get("status"), observation["evidence"]
        if status != "EVIDENCE_RESOLVED":
            return gap if type(status) is str and status in INCOMPLETE and bundle is None else contradiction
        if not (observation.get("scope") == pin["scope"] and observation.get("stream") == pin["stream"]
                and _equal(observation.get("sampled_writer_frontier"), pin["frontier"])
                and type(bundle) is dict and bundle.get("schema") == BUNDLE
                and bundle.get("status") == "EVIDENCE_RESOLVED" and bundle.get("preview_evidence_ready") is True
                and bundle.get("authorizes_action") is False
                and bundle.get("scope") == request["scope"]
                and _equal(bundle.get("valid_at"), request["valid_at"])
                and _equal(bundle.get("known_cut"), request["known_cut"])
                and bundle.get("requested") == [request["claim_key"]]
                and bundle.get("snapshot_sha256") == pin["snapshot_sha256"]
                and bundle.get("catalog_sha256") == pin["catalog_sha256"]):
            return contradiction
        claims, proofs = pin["claims"], bundle.get("proofs")
        if type(proofs) is not list or len(proofs) != len(claims):
            return contradiction
        by_key = {}
        for proof in proofs:
            if not (_shape(proof, *DESCRIPTOR, "key", "source_field", "encoding", "quote")
                    and _token(proof["key"]) and proof["key"] not in by_key and proof["key"] in claims
                    and proof["source_field"] == "body" and proof["encoding"] == "UTF-8"
                    and type(proof["quote"]) is str
                    and len(proof["quote"]) <= MAX_QUOTE
                    and _equal({k: proof[k] for k in DESCRIPTOR}, claims[proof["key"]])):
                return contradiction
            quoted = proof["quote"].encode("utf-8")
            if len(quoted) != proof["end"] - proof["start"] or _sha(quoted) != proof["span_sha256"]:
                return contradiction
            by_key[proof["key"]] = (proof, quoted)
        if type(source_bytes) is not dict:
            return gap
        output, byte_total, missing = [], 0, False
        for key in request["required_keys"]:
            proof, quoted = by_key[key]
            raw = source_bytes.get(proof["source_id"])
            if raw is None:
                missing = True
                continue
            if (type(raw) is not bytes or not 0 < len(raw) <= MAX_SOURCE or _sha(raw) != proof["source_sha256"]
                    or raw[proof["start"]:proof["end"]] != quoted):
                return contradiction
            raw.decode("utf-8")
            byte_total += len(quoted)
            if byte_total > MAX_BUNDLE:
                return contradiction
            output.append({k: proof[k] for k in (
                "key", "revision", "source_id", "source_sha256", "start", "end", "quote", "span_sha256")})
        return gap if missing else _envelope(request, "RESOLVED", output)
    except (TypeError, ValueError, KeyError, UnicodeError, OverflowError, RecursionError):
        return contradiction
