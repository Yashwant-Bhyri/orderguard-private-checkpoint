# What happened to the 40-unit paper order?

From the worktree root (Python 3 standard library and the existing Node runtime; no network):
    
    python3 -B research/memory_architecture/w1_paper_order_lifecycle/inspect_order.py

Select one as-known cut with `--case partial|replay|cancel-requested|cancel-confirmed|corrected|conflict|unknown-ack|accepted|first-fill`. Add `--json` for the exact scoped original, immutable source bytes/ranges, prior and current projections, current-local vs external status, chronology and effect accounting. See [full replay](observed.json).

| What was known at that cut | Execution facts | Unresolved |
|---|---|---|
| Original ACK missing | Actual native read found a HELD local 40-unit paper intent; no proof of adapter acceptance or fills | No second submission; retain reservation |
| Fixture acceptance of 40; E1=20, E2=19 | 39 observed executed; identical E1 delivery adds nothing | 1 arithmetically unfilled; no working/cancel disposition yet |
| Cancellation requested | Still 39 observed executed | No confirmation of cancellation |
| One unit confirmed cancelled | 39 executed + 1 explicitly cancelled | 0 units unclassified; settlement remains unknown |
| Later correction FIX-E2, linked to E2 and the prior effective tick, revises 19→18 | Now 38 executed + 1 explicitly cancelled | 1 unclassified. No imaginary new cancel or reopened working order |
| New delivery reuses E1 but changes 20→21 | Current execution total unavailable. Last internally consistent prior view is kept separately | Reconcile effect identity; never silently book +1 |

## Which part is native?

The actual local receiver generated one closed SQLite HELD order (`paper-40`, SYN buy 40, limit 10). The executed command invokes `receiver/bridge/paper-v2-shadow.mjs` once on the uncertain ACK to query the original client key **and canonical action** and re-verify the native ledger. A supplementary read-only SQLite query extracts its actual canonical action hash, quantity and row identity. The native snapshot stays at HELD with a $400 reservation at every cut. Its creation ledger event is not an original delivery, outside acceptance or actual fill. Native identity alone is not a venue incarnation: the projection additionally enrolls a **fictional** receiver, order incarnation, and pinned event stream binding that native identity.

**All** outside-register facts, the lost reply itself, effective ticks, accepted 40, fills E1/E2, cancellation and correction are explicitly synthetic. The labeled trace is not allowed to write native orders, exposure or balances. Sources are pinned at enrollment, **not authenticated exchange reports**; as-known replay is relative to this closed, ordered finite register. When only the acceptance is available, `observed_execution_units=0` means no execution reports yet; `executed_units` and the arithmetic remainder are **null**. `actual_venue_executed_units` stays null throughout. Once fixture fills arrive, reported execution arithmetic is relative only to the pinned fictional evidence. Source arrival sequence and synthetic effective time are separate. Amount units are integral fictional units; monetary settlement, fees, clearing, a broker-side idempotency contract and capacity reconciliation are not represented.

## Why not call the ordinary recovery path?

The native `orders` table and verified creation event bind the actual local request. The R5 venue-order and receipt path has separate authorities/identities; it is not evidence about this native row. Python's `ReceiverError.outcome_unknown` and `orderguard_autonomy.state.Lifecycle.UNCERTAIN` distinguish uncertainty, but the existing broker adapter can collapse it to a rejection. Its reconciliation also takes a maximum cumulative fill, which cannot represent a downward correction. Here no mutating propose/retry/release or 'not found = rejected' transition is invoked; the actual read-only shadow lookup remains non-dispatching.

`inspect_order.py` verifies the independently pinned digest of `fixture/tape/events.jsonl`, fixed read-scope association, native SQLite and source-specific typed kinds. It tracks execution IDs separately from observations; a correction must name an active execution revision. The earlier projections continue to show what could have been known then. Check `python3 -B research/memory_architecture/w1_paper_order_lifecycle/check.py` for operator-path replay against source byte ranges, historical states and native snapshot invariance. `seed.cjs` authored the one isolated fixture only and refuses an existing path; **the review command never runs it**. `enroll.py <new-directory>` reproduces the synthetic observation tape/read scope against the stored fixture DB.

**Next integration gate:** a real owner must authenticate issuer/receiver, scoped order incarnation and source progress; accurately map partial fills, correction and cancellation finality; and perform any exposure change atomically. Legacy native HELD and a signed-looking fixture string alone provide none of those guarantees.
