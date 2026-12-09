# W1 paper harness: independent black-box acceptance

**Recorded 2026-12-09 UTC.** This is an engineering test of a local, network-free paper decision CLI, not a release, model-quality study, signed mandate verifier, or exchange simulation at production scale. No real keys, orders, portfolios, GPUs, providers or exchange interfaces are involved.

## Decision in one example

Two identical final balance facts about one order (same cumulative fill, same terminal status) can arrive with different delivery IDs. When the second fact arrives, the tested build freezes the entire paper book. It does not release money twice or overspend; it **also rejects further useful work**. An otherwise identical retry with the same ID permits the next legitimate proposal. An actual contradiction in final quantity or terminal state must still freeze until reconciled.

This finding assumes one trusted, fixed receiver in a fictional world. A valid production equivalence relation needs scope, sender authority, venue/order generation, immutable order identity, terminal state, absolute quantity/units and relevant settlement economics; equal visible quantities alone are not sufficient between independent issuers. Do not turn this test into a general “ignore new delivery IDs” policy.

## Freeze and independence

- Hand-written labels are separate from wire input. The candidate only receives one unlabeled JSONL tape; no label, test-module import or oracle callback. The oracle did not inspect builder source. Public semantics were taken from the transport contract and the independent OrderGuard money/memory acceptance documents.
- Before candidate execution: manifest SHA-256 **b435de21a852bfd837d743f89ea66f65b654d480f9da4d1581bfd0d41ac6a903** (frozen/SHA256.json), 38 input records, 17 expected decisions. freeze_fixture.py documents how the original literal tables were written; no need to run it for acceptance.
- Fixture correction, not a candidate bug: frozen/evidence.tape.jsonl omitted the second scope's end marker. The CLI emitted all 16 observations, then correctly exited 2. Retained unchanged in candidate_round1/. supplemental/evidence_closed.tape.jsonl appends **only** the missing BLUE end. Zero exit; exact same seven immutable expected decision rows.
- Supplemental SHA-256 **985269663688b41d1c8925af2eda2bd6d96b2dd4eb5977cbbb11abb9b6ef9dfe** includes the closure correction plus an additional tape where tenants deliberately share book name, authority, quote and order IDs, but differ in mark and authority. This second tape was frozen after initial capacity/temporal results, before this tape's execution. It is an independent expansion, not a held-out corpus.
- Run **python3 -B sensitivity.py** to challenge the scorer. Two expected synthetic witnesses were accepted; **17/17 deliberately corrupted controls** were detected. These are oracle checks, not candidate passes. A digest format check is not independent proof of packet bytes; caller-generated witnesses are explicitly untrusted for product claims.

## Candidate results (first sealed run)

Candidate entry point SHA-256 60f1edfb361ee3923bbaab5705410900a9e78059c5b172fb6f196bf290321446, Python 3.9.6. The entrypoint hash does not pin its complete dependency closure. Three input tapes, two fresh CLI processes per tape; 55 **distinct** input rows, 23 proposed decisions; all six valid processes exited zero; semantic output matched across repeats after removing only elapsed_ns.

| Tape | Dispositions matching | Complete oracle matches | Finding |
|---|---:|---:|---|
| capacity | 5/10 | 5/10 | Inclusive cap, pending accounting, identical cumulative partial and uncertain receipt were correct up to the terminal duplicate. Five downstream outputs differed after this **one** freeze, not five independent defects. |
| evidence_closed | 7/7 | 6/7 | Missing authority/price, stale mark, sibling scope and refreshed quote behaved as expected. Rejected noncurrent read_cut returned an attributed HOLD with no model packet/digest. This is **not** a lost proposal; intentionally no packet was delivered. |
| identity | 6/6 | 6/6 | Inactive authority in sibling scope did not grant authority elsewhere. Equal wire IDs did not mix source price, reservations or cancellation. Exactly-max-age passed; one millisecond older held. |
| Total | **18/23** | **17/23** | Small deliberately adversarial corpus, not an accuracy estimate. |

Detailed results in sealed_run1/report.json and the full CLI observations next to it. Rerun with **python3 -B run_blackbox.py**; use --save NEW_FOLDER to keep a new snapshot. The original fixture's nonzero process, diagnostic output and corrected scores are in candidate_round1/. run_blackbox.py intentionally exits **1** if the stronger predeclared oracle does not fully pass (even on a healthy CLI process).

## Counterfactual (post-hoc diagnosis, not a second blind set)
**python3 -B counterfactual.py** runs six variants. Position 4,500 cents, cap 5,000; five units at 100 initially committed; verified cancel leaves one filled (=position 4,600); a new +400 is exactly affordable. One confirm and same-ID retry both allow it. New ID, otherwise equal terminal, holds it. Different terminal total, conflicting same-ID payload and different terminal type all hold it. The originating economic state never overshot the cap. Exact tapes reconstruct from the script; per-variant hashes and reports: candidate_round1/counterfactual.json.

## What's not established

- An old read_cut is rejected before the adapter. This avoids hindsight in this scenario but does not serve an “as known then” historical view. Quote effective time is tested separately from its late arrival; we have no full bitemporal replay, signed authority epoch or raw-evidence byte-span proof in this wire. For early rejection, keep packet_sha256 null and optionally add a separate rejection-receipt digest; never invent model delivery.
- Authority is a Boolean synthetic event and the starting cap is an unsigned fixture parameter. The test compares exact scoped input IDs and arithmetic, not signature validity. A signature/binding gate and independently reopened byte packet are separate future work.
- No durability, concurrent admissions, multi-instrument exposure, live capital, network semantics or exchange-scale behavior is evaluated. Deterministic rerun is not process-crash recovery. No elapsed-time SLO is inferred.
- For a policy change, add issuer/epoch identity, keep conflicting-final negative controls, repeat these identical frozen fixtures and rerun the independently generated scenario/load suites. Do not call the integrated RMS or Memory certified from these results.

## Optional signed fixture preflight (separate, not product enforcement)

The out-of-band driver in signed_preflight/ adds a pinned ephemeral **test issuer** for the original capacity tape. It signs the complete tape digest, exact tenant/book, starting position, inclusive cap in integer synthetic cents, and offline-only intent. The generated test signing key was discarded; only the public key, fixture signature and signed body remain. **python3 -B signed_preflight/check.py --run-paper** accepted the signed case and ran the same 22-row/10-decision capacity tape. Nine altered inputs were rejected by this independent driver. No product inputs, expected decisions or candidate code are changed. Direct CLI users can bypass this test driver: it provides zero evidence of cryptographically enforced production mandates, key lifecycle, replay protection or verification at the atomic reservation boundary. See signed_preflight/report.json.
