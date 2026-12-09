# Selected evidence admission | public, label-free v1

**What is checked:** did the evaluator actually receive the specified existing *selected evidence*, intact, for this case and cutoff? This read-only consumer uses the previously published folder, verifies the manifest against the caller's independently configured digest, verifies packet bytes, and then opens each declared source file to verify its exact bytes/hash/span, book, identity, and time. It rejects undeclared files inside a case mount, duplicates, late-recorded sources, and wrong requested scope/cut. The normalized receipt contains **no source text, financial quantity, recommendation, prediction, or label**. No generator, grader, private scoring data, model, or external service is involved.

**What the receipt does not say:** it does not prove that every document in the underlying world was selected, that a record is true, that an agent consumed it, that a transaction settled, or that a signature authorized an action. Content that was recorded by the cutoff but takes effect later stays visible, classified `known_not_yet_effective`. Even `known_effective_date_reached_not_adjudicated` is not a statement that the document is valid, unrevoked, relevant, or legally operative. Availability is an evidence fact; authority is a separate judgment.

**Public interface.** `admission.admit(public_directory, case_id, externally_pinned_manifest_sha256, requested_book=None, requested_known_by=None, requested_decision_at=None)` (optional parameters keyword-only). Result: `schema=og.selected-public-evidence.admission/v1`, `status=admitted_selected_set|unsupported`, `reason`, requested case/pin, admitted `scope{book,known_by,decision_at}` and `packet_sha256`, evidence references with hashes and temporal classification, scope boundary and `action=none`. On failure evidence is empty, scope/packet are not admitted, and no status about the obligation follows. Treat receipt as a point-in-time check; materialized source bytes must remain immutable or be checked again at consumption.

**Reproduce locally, from this directory:**
```sh
python3 -B admission.py --public ../long_obligation_dev/public_inputs \
  --case 4a5ccfaf5b3531 \
  --trusted-manifest-sha256 9ba049af67bb384e2f1a95593e1022babddadb558f98b45ceaa41566613f9dc8 | shasum -a 256
python3 -B audit.py
python3 -B -m unittest -v test_admission
```

Canonical CLI receipt SHA-256 for that case: `cca707b48b9b886b0c36fc36e9116087998e84afe751c1cdf1e3ec2696c31436`. [Label-free batch manifest](public_admission_manifest.json) SHA-256 `01fe21afe3962b0f3539116171bcfcf7289b642272d0c67e79105ba2026c1afc`. Wire digest is UTF-8 sorted compact JSON plus LF. All seven original public packets and 186 selected source occurrences verified. None happened to include a future-effective record; the separately pinned temporary control verified that such a record would be retained and distinguished. Nine tests, including same-byte-length corruption, missed or extra files, wrong scope/cut and digest replacement. Faults are created only in temporary public-only copies, not the frozen upstream export.
