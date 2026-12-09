# Offline evidence manifest: a receipt for what a run did and did not prove

**Result:** verified an explicitly fictional packet. Five planned operations, four offered, three decided, two ALLOW labels, **one recorded economic commitment**, one unresolved offer. Separately: two fixture test records (one pass, one skipped). None of those is a real market order, model call or executed product test. The checker itself has **19 passing validation tests**; these are not members of the fictional workload. Four separate black-box mutations failed with the required nonzero exit.

## Reproduce

From this directory, on macOS/Linux with Python 3.9+, stdlib only:

```sh
# The committed sample was produced by demo.py. This value is the evaluator-side demo pin.
python3 -B check.py --root selftest-root/fixture --policy-sha256 84bc3d1275bb2bdfaf05949f0a635993c8780dc56f8b5b307fbe769b23fdec66
OG_EVIDENCE_TEST_ROOT="$PWD/selftest-root" python3 -B -m unittest -v
python3 -B faults.py --root selftest-root
```

To make another sample, `python3 -B demo.py --new-root YOUR_NEW_DIRECTORY` writes synthetic bytes exclusively into that previously nonexistent directory and prints its policy fingerprint. Test helpers require an explicit working root; the checker itself never writes to the bundle, runs a shell command, imports code declared by the manifest or fetches any remote location. See [recorded output](selftest-root/verified.json), [CLI fault outcomes](selftest-root/negative-controls.json), and [unit test log](selftest-root/test-report.txt).

## Record shape and trust

1. An evaluator supplies a separate policy fingerprint to the checker. In the demo this is public and illustrative. In a real study obtain it from an **independently controlled** freeze/run register, not from the directory under test. There is no PKI or signing service here. A producer who controls the policy, its out-of-band pin and all evidence can fabricate a self-consistent story.
2. The policy pins exact bytes of the runner description, experiment input, gold, environment and independently sealed run metadata. Metadata binds run ID, boundary, recipe, seed, clock origin, candidate process exits where applicable, and hashes of offers, outcomes, effects and test observations. A manifest separately declares the relative path and digest of every required role. Rehashing an edited observation **and its manifest field** still fails the independent seal. SHA-256 tests integrity, not authorship or correctness. A gold file's presence does not score it.
3. Declare one boundary: `fixture_only` or `paper_cli`. The verifier requires exact agreement between the manifest, pinned policy, and pinned run observation, not an orderable “at least as good as” tier; paper CLI additionally requires a zero exit and nonsynthetic clock. Fixture-only is the exercised positive boundary. A future genuine CLI packet requires independently witnessed process evidence; a claimed zero exit is not a live observation by this offline checker. Integrated/native/production certification is deliberately unsupported, even with a rewritten policy. A pass certifies internal record integrity, **not** that any real ledger or service committed state.
4. Recompute memberships by unique planned and offered op IDs, normalized decision rows and independent effect rows. Only distinct reserve commit IDs on matched ALLOW rows count as committed here. Repeated IDs, an unoffered completion or a commitment on HOLD fail. Missing outcomes remain unresolved. Test identifiers are counted separately. This tiny schema covers one paper reserve per operation; multi-fill, cancel/amend, idempotent-retry lineage, atomic native ledger and complete end-of-run reconciliation need versioned extensions, not inferred metrics.
5. For each measured phase in each observed outcome, verify start, end and elapsed on the same declared clock. Missing/skipped must carry **null** stamps and duration, never a synthesized zero. A true zero with identical originating ticks is accepted. The fixture's queue has one measured zero, one missing and one skipped; these counts make a misleading all-zero queue visible. Counters cannot establish the trustworthiness of a clock. Never interpret synthetic ticks as nanoseconds or extrapolate them as throughput. The checker reports integrity, not green business outcomes; a genuine failed test can and should be recorded honestly.

**Data boundary:** pass the study root explicitly. The POSIX reader descends using directory handles and no-follow flags. It rejects absolute names, traversal, symlink files/directories, nonregular or multiply-linked files, role/path aliasing, duplicate JSON keys, nonfinite numeric literals and oversized bundles (8 MiB/file; 24 MiB total). It reads only declared roles plus the two control files, never recursively enumerates neighboring project files. Use synthetic isolated snapshots; this is not a filesystem sandbox for hostile processes, a secret manager, or an invitation to inspect production data.

**Next acceptance:** a separate evaluator must supply actual offline CLI receipts and independent committed-store evidence before anyone describes a packet as candidate evidence. Do not silently synthesize them from healthy process output. Preserve the [observability/benchmark handbook](../../../docs/rms/handbook/01_OBSERVABILITY_EVAL_BENCH.md) distinction between transport integrity, business correctness, sustained capacity and deployment readiness.
