"""Offline fixture: measure exact evidence that crossed the actual MCP stdio boundary."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import selectors
import sqlite3
import subprocess
import sys
import tempfile
import time

QUERY = {"claim_key": "brief", "valid_at": 50, "earlier_known_cut": 14, "later_known_cut": 20}
EXPECT = {
    "earlier": (("probe", "v1", "sensor-1"), ("brief", "b1", "brief-1")),
    "later": (("probe", "v2", "sensor-2"), ("brief", "b2", "brief-2")),
}
EXPECT_CLOSURE_STATUS = {"baseline": "EVIDENCE_RESOLVED", "missing_later": "MISSING_EVIDENCE"}
TOOL = "compare_memory_evidence"
LIMIT = 512 * 1024


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return {"bytes": len(data), "sha256": sha(data)}


def require(condition, label):
    if not condition:
        raise ValueError(label)


def distinct_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON keys in received MCP frame")
    return result


def decode(data):
    return json.loads(data, object_pairs_hook=distinct_object)


class Wire:
    """One bounded newline-delimited stdio JSON-RPC session, no SDK reserialization."""

    def __init__(self, process):
        self.process = process
        self.buffer = b""

    def send(self, method, params, request_id=None):
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        if request_id is not None:
            msg["id"] = request_id
        self.process.stdin.write(json.dumps(msg, ensure_ascii=True).encode() + b"\n")
        self.process.stdin.flush()

    def result(self, request_id):
        until = time.monotonic() + 8
        with selectors.DefaultSelector() as sel:
            sel.register(self.process.stdout, selectors.EVENT_READ)
            while True:
                if b"\n" in self.buffer:
                    line, self.buffer = self.buffer.split(b"\n", 1)
                    require(len(line) <= LIMIT, "received MCP line exceeds fixture limit")
                    message = decode(line)
                    require(message.get("jsonrpc") == "2.0", "not a JSON-RPC 2.0 response")
                    if "method" in message and "id" not in message:
                        continue  # protocol notifications are not results
                    require(message.get("id") == request_id and "result" in message and "error" not in message,
                            "missing matching successful RPC result")
                    return line, message["result"]
                wait = until - time.monotonic()
                require(wait > 0 and sel.select(wait), "timed out receiving MCP subprocess stdout")
                incoming = os.read(self.process.stdout.fileno(), 65536)
                require(incoming and len(self.buffer) + len(incoming) <= LIMIT, "stdio EOF or response exceeds limit")
                self.buffer += incoming


def wire_call(root, scratch, config):
    # No parent HOME, provider credentials, live receiver, or resource transport is passed.
    env = {"PATH": os.environ.get("PATH", os.defpath), "PYTHONPATH": str(root / "python"),
           "HOME": str(scratch), "ORDERGUARD_HOME": str(scratch), "OG_LLM": "replay",
           "ORDERGUARD_RECEIVER_URL": "", **config}
    with subprocess.Popen([sys.executable, "-B", "-m", "orderguard_mcp"], cwd=scratch, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        try:
            wire = Wire(process)
            wire.send("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                     "clientInfo": {"name": "synthetic-evidence-receipt", "version": "1"}}, 1)
            _, init = wire.result(1)
            require(init["serverInfo"]["name"] == "orderguard", "unexpected MCP server")
            wire.send("notifications/initialized", {})
            wire.send("tools/list", {}, 2)
            _, listing = wire.result(2)
            tool = next((item for item in listing["tools"] if item["name"] == TOOL), None)
            require(tool is not None, "configured Memory comparison tool is not listed by MCP")
            require(tool["annotations"]["readOnlyHint"] is True, "MCP tool is not marked read only")
            wire.send("tools/call", {"name": TOOL, "arguments": QUERY}, 3)
            line, reply = wire.result(3)
            require(not reply.get("isError") and len(reply["content"]) == 1 and reply["content"][0]["type"] == "text",
                    "expected one MCP text result without a tool error")
            text_bytes = reply["content"][0]["text"].encode("utf-8")
            dto = decode(text_bytes)
            require(dto == reply["structuredContent"], "decoded text and structured payload disagree")
            return line, text_bytes, dto
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def catalog_rows(path, catalog_id, catalog_hash):
    # Independent, closed fixture read with no production Memory API or renderer.
    with sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        cat_kind, cat_scope, cat_body = conn.execute("SELECT kind,origin,body FROM log WHERE id=?", (catalog_id,)).fetchone()
        require(cat_kind == "memory-evidence-catalog-v1" and sha(cat_body.encode()) == catalog_hash, "catalog pin mismatch")
        revisions = decode(cat_body)["revisions"]
        sources = {sid: (kind, scope, body.encode()) for sid, kind, scope, body in conn.execute(
            "SELECT id,kind,origin,body FROM log WHERE kind=?", ("memory-evidence-source-v1",))}
    return cat_scope, {(r["key"], r["revision"]): r for r in revisions}, sources


def observed_section(label, cut_payload, expected_status, catalog, sources, scope, cut):
    require(cut_payload["status"] == expected_status and cut_payload["preview_evidence_ready"] == (expected_status == "EVIDENCE_RESOLVED")
            and cut_payload["scope"] == scope and cut_payload["known_cut"] == cut and cut_payload["valid_at"] == QUERY["valid_at"]
            and cut_payload["authorizes_action"] is False, "wrong status, time, scope, or authority at " + label)
    proofs = cut_payload["proofs"]
    if expected_status != "EVIDENCE_RESOLVED":
        require(proofs == [] and cut_payload.get("unresolved_key") == "probe", "missing closure disclosed partial or stale proof")
        return {"status": expected_status, "unresolved_key": "probe", "received_spans": [], "received_quote_bytes": 0}
    expect = EXPECT[label]
    require([(p["key"], p["revision"], p["source_id"]) for p in proofs] == list(expect),
            "incomplete, duplicated or unexpected received proof set at " + label)
    spans = []
    for index, proof in enumerate(proofs):
        rev = catalog[proof["key"], proof["revision"]]
        ref = rev["pointer"]
        require(all(proof[k] == v for k, v in ref.items()) and proof["dependencies"] == rev["deps"], "returned occurrence differs from pinned catalog")
        kind, actual_scope, raw = sources[proof["source_id"]]
        start, end = proof["start"], proof["end"]
        quote = proof["quote"].encode("utf-8")
        require(kind == "memory-evidence-source-v1" and proof["source_field"] == "body" and proof["encoding"] == "UTF-8"
                and actual_scope == scope and 0 <= start < end <= len(raw) and sha(raw) == proof["source_sha256"]
                and raw[start:end] == quote and sha(quote) == proof["span_sha256"], "received span is not the exact scoped occurrence")
        spans.append({"payload_path": [label, "proofs", index, "quote"], "key": proof["key"], "revision": proof["revision"],
                      "source_id": proof["source_id"], "source_sha256": sha(raw), "source_bytes_half_open": [start, end],
                      "received_quote_base64": base64.b64encode(quote).decode("ascii"), "received_quote": blob(quote)})
    return {"status": expected_status, "received_spans": spans, "received_quote_bytes": sum(s["received_quote"]["bytes"] for s in spans)}


def capture(root):
    research = root / "research/memory_architecture/w1_memory_evidence_bundle"
    sys.path[:0] = [str(research), str(root / "python")]
    from fixture import make
    from orderguard_memory.evidence_bundle import ClaimRequest, read_evidence_bundle
    arms = {}
    with tempfile.TemporaryDirectory(prefix="og-mcp-received-") as tmp:
        for arm in EXPECT_CLOSURE_STATUS:
            scratch = Path(tmp) / arm
            scratch.mkdir()
            path = scratch / "scope.sqlite"
            image, pin = make(path, unavailable=arm == "missing_later")
            scope, cat, sources = catalog_rows(path, pin.catalog_id, pin.catalog_sha256)
            require(scope == pin.scope, "independent catalog scope differs from enrollment")
            require(("sensor-2" in sources) == (arm == "baseline"), "fixture did not withhold intended correction")
            values = (str(path), scope, sha(image), pin.catalog_id, pin.catalog_sha256)
            config = {"ORDERGUARD_MEMORY_EVIDENCE_" + name: value for name, value in zip(
                ("EXPORT", "SCOPE", "EXPORT_SHA256", "CATALOG_ID", "CATALOG_SHA256"), values)}
            line, tool_text, received = wire_call(root, scratch, config)
            require(received["status"] == ("CHANGED" if arm == "baseline" else "COMPARISON_UNAVAILABLE")
                    and received["authorizes_action"] is False and "never instructions" in received["data_notice"],
                    "unexpected operator outcome, authority or source role")
            cuts = {}
            for label in ("earlier", "later"):
                know = QUERY[label + "_known_cut"]
                expected_status = "EVIDENCE_RESOLVED" if label == "earlier" else EXPECT_CLOSURE_STATUS[arm]
                # Direct retrieval is a paired reference measurement, NOT an internal trace from the subprocess.
                retrieved = read_evidence_bundle(image, pin, (ClaimRequest(QUERY["claim_key"]),),
                                                 valid_at=QUERY["valid_at"], known_cut=know)
                expect = observed_section(label, retrieved, expected_status, cat, sources, scope, know)
                actual = observed_section(label, received[label], expected_status, cat, sources, scope, know)
                require(expect == actual, "independent reference retrieval and received evidence diverge")
                cuts[label] = {"known_cut": know, "direct_reference_status": retrieved["status"],
                               "direct_reference_spans": len(expect["received_spans"]), **actual}
            require(path.read_bytes() == image, "MCP changed the source snapshot")
            arms[arm] = {"snapshot": blob(image), "catalog_sha256": pin.catalog_sha256, "scoped_source_rows_retained": len(sources),
                         "declared_later_dependency_order": [[k, v] for k, v, _ in EXPECT["later"]],
                         "jsonrpc_response_bytes_excluding_newline": blob(line), "decoded_mcp_text_utf8": blob(tool_text),
                         "tool_status": received["status"], "cuts": cuts}
    require(arms["baseline"]["cuts"]["earlier"] == arms["missing_later"]["cuts"]["earlier"],
            "the historical view changed in the missing corrected-source arm")
    return {"schema": "orderguard.memory.synthetic-mcp-receipt/v1", "tool": TOOL, "query": QUERY,
            "scope": scope, "arms": arms, "boundary": "actual stdin/stdout MCP JSON-RPC subprocess; decoded MCP tool data only",
            "historical_quote_span_manifest_unchanged": True, "scope_is_fixture_enrollment_not_issuer_authentication": True,
            "limits": ["Direct reference retrieval is separate from the subprocess and is not an internal trace.",
                       "Source offsets identify the stored occurrence, not the JSON response offset.",
                       "No runtime compaction, subsequent request, model/provider or semantic verdict observed."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    print(json.dumps(capture(args.repo.resolve()), ensure_ascii=True, sort_keys=True, indent=2))
