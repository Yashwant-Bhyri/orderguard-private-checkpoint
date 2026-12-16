"""Author-only synthetic enrollment for one fictional archive review."""
import hashlib
import json


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(value).hexdigest()


ISSUER = "synthetic-archive-custodian"
SCOPE = {"tenant": "paper-lantern-archive", "book": "west-gallery", "generation": "fixture-1"}
REVIEW = "lantern-storage-review"
JOB = "reopened-lantern-23"
NOTICE = digest(b"fictional notice: west gallery, reopened lantern 23")
CUT = {"scope": SCOPE, "committed_seq": 23,
       "head_sha256": digest(b"fictional west-gallery writer head 23"), "effective_tick": 314}
SOURCE_ROWS = (
    ({"seq": 21, "claim_key": "storage-humidity", "arrival_id": "sensor-21",
      "producer": "gallery-fixture", "kind": "revision",
      "source_text": "湿度： storage at or below 43% RH."}, "43% RH"),
    ({"seq": 23, "claim_key": REVIEW, "arrival_id": "review-23",
      "producer": "gallery-fixture", "kind": "decision",
      "source_text": "西廊： review paper lantern storage."}, "paper lantern storage"),
)


def enrollment_bytes():
    # This is a synthetic source receipt, not a pickup forecast. In an actual
    # trial the digest is read from the pinned pending row, not recomputed here.
    required = []
    for entry, quote in SOURCE_ROWS:
        raw, span = entry["source_text"].encode("utf-8"), quote.encode("utf-8")
        start = raw.index(span)
        required.append({**{k: v for k, v in entry.items() if k != "source_text"},
                         "source_sha256": digest(raw), "span_sha256": digest(span),
                         "start": start, "end": start + len(span), "quote": quote})
    receipt = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED",
               "authorizes_action": False, "roots": [REVIEW], "cut": CUT,
               "required": required, "optional": [], "optional_truncated": False}
    return wire({"schema": "og.single-review.enrollment/v1", "issuer": ISSUER,
                 "scope": SCOPE, "review": REVIEW, "job_id": JOB, "notice_id": NOTICE,
                 "current_cut": CUT, "receipt_sha256": digest(wire(receipt)),
                 "required": [entry for entry, _ in SOURCE_ROWS]})


def observation_bytes(*, observed_run, enrolled_digest, observed_scope, fresh_cut, captured_stdout):
    """Assemble simulated observer bytes; this does not attest provenance."""
    if type(captured_stdout) is not bytes or not 0 < len(captured_stdout) <= 131072:
        raise ValueError("nonempty bounded raw stdout required")
    return wire({"schema": "og.single-review.observation/v1", "issuer": ISSUER,
                 "run_id": observed_run, "enrollment_sha256": enrolled_digest,
                 "observed_scope": observed_scope, "fresh_cut": fresh_cut,
                 "pickup_wire_sha256": digest(captured_stdout)})
