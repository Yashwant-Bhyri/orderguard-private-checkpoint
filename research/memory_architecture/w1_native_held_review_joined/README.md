# Offline joined consumer: retained stock handoff required

**Official native joined status: `BLOCKED_REAL_HARNESS` on this host.** This checkout targets #2 `ea804ac0ccd44b7a68d310d520cf8448b57b79a1`. It does not merge #5 `21d4a4b8c9bc19f294b75f60be10edc6df1f22d0` or #6 `27c66b030ecaab80948161d2283b668b94d9fedd`. The #5 acceptance parser/helper are imported only from a separately verified exact checkout; the unrelated host changes are not used. The #6 CLI is invoked only offline against preexisting retained closed files with externally pinned enrollment. There is no substitute native producer.

Path 3 [reported a separately independently reviewed supervised run](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/4#issuecomment-7584435572); its exact local fixture source/closed ledgers and a pre-provisioned stock CLI with local `tsx` were not available for this run. The prior witness deletes its temporary ledgers at exit. Linux user network namespaces were unavailable here, so no stock Bridge writer was started. This code makes no claim of actual joined receiver creation, cold restart, held-state verification or cross-run transplant on this host.

## What did run

From this directory on the #2 checkout, with its ordinary Python dependencies:

```sh
python -B join.py --check-offline-fence
python -B join.py --memory-only
python -B -m unittest -v test_join.py
python -B join.py  # expected exit 3; no unpinned stock fallback
```

A compiled Linux x86-64 seccomp launcher is verified before either offline entry point, with only stdin/stdout/stderr descriptors passed. A new exec was denied IPv4, IPv6 and named UNIX socket creation; an unnamed local socketpair still worked. A Node sanity probe denied a loopback bind. No Bridge launch is permitted by this network-deny fence. The owned non-networked subprocess is not a claim about protecting a malicious host, inherited remote services, handoff provenance, or arbitrary extension code.

Memory-only mode uses six fresh stock Python MCP children under that fence: original exact Stage 0 quote **25** at sequence 2; actual append to the *same* Memory writer while the active publication remains unchanged yields `PUBLICATION_LAG` and no proof at sequence 3; replacement publication yields exact **15** at sequence 3. The proof ages, independent source file, UTF-8 offsets and hashes, and the actual JSON-RPC frame bytes/digests are checked. The separate enrolled sibling **stream** resolves the same evidence before, during, and after; this is not a guarantee of same-stream independence under publication lag. Memory-only mode deliberately constructs no native evidence and does not pretend to run native negative reads. Unit tests also verify that wrong book, same-scope wrong review and cross-generation routes fail before the Memory callback.

## Retained fixture seam, once reviewed producer materials exist

Use separately checked out exact #5 and #6 (with **already local** dependencies; the tool does not install anything):

```sh
python -B join.py --handoff "$handoff_abs" --sha256 "$independent_handoff_sha256" \
  --binding-checkout "$path5_abs" --stock-checkout "$path6_abs"
```

The host supplies a digest-pinned limited JSON envelope with schema `og.path1.retained-stock-held-join/v1`, the exact `stock_commit`, `binding_commit`, full `producer_fixture_commit`, `producer_capture` (bounded file ref), and `pins` for `target`, `foreign`, and `sibling`. Every file ref is `{"file":"relative-within-handoff","sha256":"..."}`. Each pin supplies:

- `ledger`, `scope`, and `source_public` file pins from independent enrollment (no private keys);
- `expected_identity`: exact #6 identity shape, with scope, persisted opaque review ID, native order and client order IDs, action hash, held event sequence/hash and exact committed native head sequence/hash; pin this against independently retained scope and raw ledger bytes, never from the stock reader stdout being checked;
- `expected_held_cents`: positive integer for this native order, and `expected_economics`: `day, orders_total, held_orders, filled_orders, held_cents, filled_cents, used_cents` from an independently checked baseline after fixture setup. These are closed-ledger daily notional values, not external cash/settlement/portfolio claims.

The target and foreign stock orders must share native order ID/action digest and have different scopes and opaque review IDs. The genuine sibling must be a distinct persisted held review in the same closed native book at the same retained frontier as target. The observer independently checks native scope metadata, the full event hash chain and positive held row, verifies exact stock read captures with the pinned #5 parser, and reruns stock reads with the wrong ID in each independently enrolled book. Foreign evidence and same-scope wrong-review evidence are refused *before* any Memory call. Native rows/event head, actual held reservation/economic sum and whole SQLite SHA are compared before and after the Memory journey. The observer itself has no send/approval/retry/review/receiver endpoint. No claim is made about requests outside this observer.

The optional closed join is **unrun** on this host and needs the actual retained fixture, installed local stock dependencies, and independent review. Even successful offline file verification is labelled `CLOSED_STOCK_JOIN_OBSERVED` and cannot claim the producer cold restart from a caller assertion. Independent review must connect supervised producer and cold-restart receipts to the same raw bytes and exact checkout. Compaction and model delivery are separate. Repeat transplants with two real independently retained healthy runs only when these artifacts are available.
