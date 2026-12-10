"""Independent required-source and knowledge-cut controls for a fictional read."""

from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SANDBOX = Path("/usr/bin/sandbox-exec")
NETWORK_DENIAL = "(version 1) (allow default) (deny network*)"


def digest(raw):
    return sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def quote_span(key, source_id, revision, raw, quote):
    exact = quote.encode("utf-8")
    start = raw.index(exact)
    return {
        "key": key, "revision": revision, "source_id": source_id,
        "source_sha256": digest(raw), "start": start, "end": start + len(exact),
        "quote": quote, "span_sha256": digest(exact),
    }


def frozen_fixture():
    # Requirements, observed source bytes, and request are independently fixed.
    # The policy and estimate are never optional for the target claim.
    frozen_request = {
        "scope": "fictional/archive/north", "claim_key": "target-count", "valid_at": 72,
        "known_cut": 17, "required_keys": ["policy", "target-count", "valuation"],
    }
    source_specs = {
        "policy": ("source-policy", "policy-r1", "前 note: cumulative method.", "cumulative method."),
        "target-count": ("source-title", "target-r5", "前 α\nCafé: 4 crates.\n後", "Café: 4 crates."),
        "valuation": ("source-cost", "value-r2", "前 sheet\né3 per crate.\n後", "é3 per crate."),
    }
    sources = {row[0]: row[2].encode("utf-8") for row in source_specs.values()}
    spans = [quote_span(key, sid, rev, sources[sid], quote) for key, (sid, rev, _, quote) in source_specs.items()]
    observed = {
        "schema": "orderguard.joined-evidence/v1", "status": "RESOLVED",
        "request": deepcopy(frozen_request), "spans": spans, "authorizes_action": False,
    }
    return frozen_request, sources, observed


def mutations(envelope):
    altered_cut = deepcopy(envelope)
    altered_cut["request"]["known_cut"] -= 1

    missing_span = deepcopy(envelope)
    missing_span["spans"].pop()

    plausible_shorter_request = deepcopy(missing_span)
    plausible_shorter_request["request"]["required_keys"].pop()

    nonidentical_quote = deepcopy(envelope)
    span = next(row for row in nonidentical_quote["spans"] if row["key"] == "target-count")
    span["quote"] = span["quote"].replace("é", "e\u0301")
    substituted = span["quote"].encode("utf-8")
    span["end"] = span["start"] + len(substituted)
    span["span_sha256"] = digest(substituted)

    return {
        "same_scope_and_sources_but_wrong_knowledge_cut": altered_cut,
        "one_required_source_missing": missing_span,
        "self_consistent_but_shorter_caller_declared_closure": plausible_shorter_request,
        "visually_equivalent_quote_has_different_utf8_bytes": nonidentical_quote,
    }


@unittest.skipUnless(sys.platform == "darwin", "macOS network sandbox required")
class IndependentEvidenceJoinTests(unittest.TestCase):
    def setUp(self):
        self.request, self.sources, self.packet = frozen_fixture()
        self.consumer = Path(os.environ.get("OG_TEST_JOINED_CONSUMER", str(
            Path(__file__).with_name("system_one_read.py"),
        ))).absolute()
        self.assertTrue(self.consumer.is_file(), "expected reviewed System One consumer script")
        self.assertTrue(SANDBOX.is_file(), "macOS network sandbox missing")

    def observe(self, envelope):
        raw = encode(envelope)
        # The transport digest follows the exact bytes in each trial. The
        # trusted request, expected coverage and source bytes never follow a
        # substituted packet or its claimed coordinates.
        enrollment = encode({
            "request": self.request,
            "packet_sha256": digest(raw),
            "source_text": {key: val.decode("utf-8") for key, val in self.sources.items()},
        })
        with tempfile.TemporaryDirectory(prefix="og-independent-evidence-") as tmp:
            pin = Path(tmp) / "enrollment.json"
            pin.write_bytes(enrollment)
            proc = subprocess.run(
                [str(SANDBOX), "-p", NETWORK_DENIAL, sys.executable, "-B", str(self.consumer),
                 "--enrollment", str(pin)],
                input=raw, capture_output=True, check=False, cwd=tmp, timeout=15, close_fds=True,
                env={"HOME": tmp, "TMPDIR": tmp, "PATH": os.defpath, "PYTHONDONTWRITEBYTECODE": "1"},
            )
            self.assertEqual(pin.read_bytes(), enrollment)
            self.assertEqual(list(Path(tmp).iterdir()), [pin])
            return proc

    def test_matching_request_resolves_exact_unicode_spans(self):
        actual = self.observe(self.packet)
        self.assertEqual(actual.returncode, 0, actual.stderr)
        loaded = json.loads(actual.stdout)
        self.assertIs(loaded["authorizes_action"], False)
        self.assertEqual(loaded["status"], "RESOLVED")
        delivered = json.dumps(loaded, ensure_ascii=False).encode()
        for span in self.packet["spans"]:
            raw = self.sources[span["source_id"]]
            exact = raw[span["start"]:span["end"]]
            self.assertEqual(span["source_sha256"], digest(raw))
            self.assertEqual(span["span_sha256"], digest(exact))
            self.assertEqual(span["quote"].encode("utf-8"), exact)
            self.assertIn(exact, delivered)

    def test_new_digest_cannot_cure_scope_cut_closure_or_literal(self):
        for name, changed in mutations(self.packet).items():
            with self.subTest(name=name):
                self.assertNotEqual(digest(encode(changed)), digest(encode(self.packet)))
                result = self.observe(changed)
                self.assertEqual(result.returncode, 2, result)
                self.assertEqual(result.stdout, b"")

    def test_expected_gap_abstains_and_partial_gap_is_invalid(self):
        gap = deepcopy(self.packet)
        gap["status"] = "UNAVAILABLE"
        gap["spans"] = []
        actual = self.observe(gap)
        self.assertEqual(actual.returncode, 0, actual.stderr)
        decoded = json.loads(actual.stdout)
        self.assertEqual(decoded["status"], "UNAVAILABLE")
        self.assertIs(decoded["authorizes_action"], False)
        self.assertNotIn("Café".encode(), actual.stdout)
        gap["spans"] = self.packet["spans"][:1]
        leak = self.observe(gap)
        self.assertEqual(leak.returncode, 2, leak)
        self.assertEqual(leak.stdout, b"")


if __name__ == "__main__":
    unittest.main()
