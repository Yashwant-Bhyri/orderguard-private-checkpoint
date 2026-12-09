# G1a feasibility: two real runtime domains; combined admission is blocked

**Outcome:** real Memory read/write/restart passes its narrow fixture. The file-backed native paper receiver passes its own distinct controls. No scoped, atomic cross-domain admission binding was established. No recommendation from Memory was submitted as an order. This is **not** a passing G1 end-to-end result and does not change the frozen v0 disposition.

## Reproduce

From Bud's checkout, `cd research/memory_architecture/w1_g1_vertical_slice` and run:

```sh
python3 -B run.py
# Optional: preserve synthetic SQLite stores. Path must NOT already exist:
python3 -B run.py --artifacts /tmp/choose-a-new-g1a-directory
```

Requires local Node with node:sqlite, an existing tsx installation resolved via the sibling orderguard checkout's node_modules, and Python with SQLite + FTS5. No install, network client, provider, GPU, model, credentials or trading account is used. Read-only stub literally repeats the Memory observation and carries no authority. A full child-process trace, source and own-harness hashes are in `results.json`; retained synthetic DBs and a second trace are in `artifacts-run2/`. The two full runs were identical except OS PIDs. Ten fresh processes per run, not ten concurrent agents. Direct DB inspection opens immutable read-only only after all processes close and absence of uncheckpointed WAL is confirmed.

## Two iterations, separate interpretations

1. **Freeze then exercise public APIs:** [frozen contract](PROTOCOL.md) and separate Python/Node seeds. Native test fixture A has one USD 1,000 daily cap, step-up above USD 500 and a fixed synthetic mark. `ReceiverCore.propose` created a genuine held order of USD 600. Another USD 500 received `daily_cap` and left one order. Memory independently filed an exact quotation and returned its source, traceable via `why`. A trusted caller flag and per-fixture file isolation are **not** issuer authentication. The native synthetic demo policy is not a signed live mandate.
2. **Fresh-process boundary challenge:** at Memory log head 1, current ceiling observation was USD 1,000. A new observation moved it to USD 400 at log head 2. A fresh reader still reconstructed the earlier USD 1,000 date and byte-exact original document. Actual fresh native reader saw identical native ledger head/orders before and after that correction. This illustrates separate version domains; it neither proves a trade should have been refused nor says the native receiver ignored a genuine signed revocation. We deliberately never told it that Memory's observation was authority. The paper file refused a different mandate at open. Same request after restart replayed without a new effect. A genuine native revoke canceled the hold, blocked a new request, and survived reopening. A different fixture account remained able to accept an independent USD 400 paper request. These are fresh-process opens, **not crash or race certification**. During harness development an OS SQLite read-only WAL open failed before report emission; the final strictly closed/read-only inspection with no outstanding WAL was run successfully twice.

## What exactly blocks composition

- `python/orderguard_memory/store.py`: public `Memory.add/get/file/query/why/verify`; local `log.n/hash` verifies history. Public read outputs do not provide an authenticated tenant/mandate/generation/currentness token for a receiver reservation. `query(as_of=...)` is not certification of two-dimensional valid-time + commit-cut retrieval.
- `receiver/core/receiver-core.ts`: `ProposedOrder` admits exactly five declared fields: symbol, side, quantity, limitPrice, clientOrderId. Its actual commit checks local revocation, idempotency, signed-policy revision when configured, expiry, native budget and portfolio limits within the native transaction. Its order row includes an action hash and its event includes local mark and notional; neither durably binds a scoped Memory snapshot/relevant external source generation. A local unauthenticated observation digest can't substitute for the authoritative generation. The concrete native `Authority.isActive()` surface yields a boolean, not a source-generation CAS spanning Memory and native commit.
- A preflight compare followed by two uncoordinated commits has a race even if this sequential fixture appears correct. Passing a hash as `clientOrderId`, stuffing it into an unused field, adding an external marker after admission, or setting a “trusted” flag would not fix it. A matching historical head does not establish current head.

## Proposed minimum adapter, not implemented or approved here

Add a narrow, versioned paper-only admission envelope naming (tenant/book, mandate incarnation, request/action digest, scoped **diagnostic** Memory snapshot receipt + evidence coverage) and, separately, expected **authoritative** policy/quote/reservation generation vector. Use a designated authority owner that can fence changes and serialize reservation + authoritative generation comparison; if there is no enforceable fence on a required external source stream, return unavailable. A cache with a recent hash is not such a fence. Never make Memory the authoritative owner of an economic permission. Under the same durable receiver commit, recheck all required generations and action binding, reserve or refuse, save checked vector, evidence reference, decision ID and replay disposition. Persist the independent source receipt and make its cut verifiable on restart. Distinguish observation, recorded receipt, replay, and actual owner approval. Specify who owns any shared cap across books; one SQLite file per disjoint test book does not prove a shared budget.

**Exit test before promotion:** independently authored cases for successful fresh admit, intervening independently valid revocation/revision, wrong scope/incarnation, two actual writers against one shared constrained budget, post-commit/pre-ack retry, and a distinct clean scope. Score native persisted rows and independent control outcomes. No live APIs, external model, GPU, large-scale rollout or production edit is justified by this feasibility check.
