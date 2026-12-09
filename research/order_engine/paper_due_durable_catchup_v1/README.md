# Catch up on a paper review after the timer actually stops

**The February 3 reminder was missed, not executed.** The original timer process was killed and reaped before it came due. On its first startup afterward, a fresh process found the still-open review and durably recorded **one** attention occurrence. Another startup offered that same occurrence until it was acknowledged. After local acknowledgement, the next startup offered none. The business duty itself stayed open.

[Captured run](observed/capture.json), SHA-256 `9e617b672c15cc69a96a221fbc801ac636699ce54c11643aa93783ecfcb104cc`. No financial writes, account reads, notification, or owner delivery. “Acknowledged” means **the local attention occurrence was acknowledged**, not that a person saw a notice or that the obligation was fulfilled.

## What actually ran

* The [runner](runner.py) consulted the existing public [MCP ledger_view(item_id)](../../../python/orderguard_mcp/core.py) for the still-open B1 lookup obligation. Its [source](observed/accountability.json) is an exact disposable copy of the [previous joined duty case](../paper_due_after_receiver_gap_v1/README.md), never edited in this run. B2 is also open and due, but it is a different obligation and not enrolled for this reminder.
* The existing MCP agenda computes due/overdue when read. It does not persist who already noticed one due occurrence. The R5 cancellation outbox serves a different, potentially economic action; it was not repurposed. The **new opt-in** local SQLite owner stores only an enrolled one-shot rule, unique attention occurrence, local acknowledgement and monotonic last-seen clock. It is not an order/economic ledger, a second duty writer, or a production MCP change.
* The [controller](campaign.py) launched a real Python watcher, waited for its flushed pre-due startup result, verified it was alive, then sent SIGKILL and waited for OS exit **−9**. While no runner was alive it advanced the injected clock and made a read-only inspection. The pre-kill and while-down SQLite files both had SHA-256 `866ea2069472cebbc3caeb51dca70462c168e39fb89c7436d20c3ac6e13b3529`: zero occurrences, one enrollment, no acknowledgement. The controller observed ~151 ms of actual process absence before startup. **It did not observe a two-day real outage.** The real process boundary and synthetic days are separate evidence; saved physical files cannot independently prove a historical OS signal.
* First startup read B1 again and committed one occurrence at history seq 2. The next startup before acknowledgement returned the *same ID*, not a new work item. Wrong scope, wrong generation and wrong occurrence each failed before acknowledgement; physical state remained unchanged. An exact local acknowledgement committed at seq 3, a repeated acknowledgement added nothing, and another fresh interpreter confirmed no pending ID. The [final file](observed/final_restart.sqlite) has exactly three lifecycle events (enroll, identify, acknowledge), one occurrence and one bound acknowledgement. The post-ack later scan advances only its observed-clock watermark.

## Clocks and scope

| Fact | Value | Meaning |
|---|---|---|
| Native bookkeeping item opened | Feb 2 13:00 UTC | Existing captured paper duty. |
| Native obligation due | **Feb 3, date only** | Not a timed deadline or an order command. |
| Rule enrolled | Feb 2 16:00 UTC, local seq 1 | The optional paper timer registers B1 in one named scope/generation. |
| Scheduled attention time | **Feb 3 09:00 UTC** | A separate, explicitly authored reminder rule, not inferred from the source. |
| First observed/committed as owed | **Feb 4 10:00 UTC**, seq 2 | Next actual startup in the injected setting. No fictitious Feb 3 execution. |
| Local acknowledgement | Feb 4 10:05 UTC, seq 3 | Acknowledges only that one attention identity. |
| Subsequent startup | Feb 5 09:00 UTC | Already acknowledged, no pending item. |

Observation and commit use the same injected UTC instant in each fixture transaction; the SQL sequence orders durable events. They are not independently measured wall clocks. There is no new broker fact or separate external evidence-arrival clock in this parcel; late execution evidence versus time-of-review is exercised in the [earlier due/outage handoff](../paper_due_after_receiver_gap_v1/README.md). Never run these unrelated synthetic timelines together or as a live time source.

Occurrence identity is derived from operator-bound attention scope, store generation, pinned source revision, B1, rule version, and scheduled instant. A local uniqueness constraint and a transaction prevent two durable identifications for that identity. The pending item can be *presented repeatedly* before an acknowledgement: this is not exactly-once external delivery. An externally supplied label is not multi-tenant authentication. The supplied installation and pins belong to the trusted local fixture operator; repair/reinstall can create a different generation. Missing state is not initialized by restart, and an unexpected source revision, incorrect scope, clock rewind, or missing enrollment cannot be used as evidence of completion. The fixed source image is deliberately conservative: the candidate does not follow arbitrary live source amendments.

## Inspect or repeat

For independent acceptance, inspect the captured DBs read-only, no need to run a new campaign:

```sh
D=research/order_engine/paper_due_durable_catchup_v1
sqlite3 -readonly "$D/observed/final_restart.sqlite" \
 "SELECT seq,kind,observed_at_utc,recorded_at_utc FROM history ORDER BY seq;"
```

For a **new** disposable run from the checkout root:

```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' \
 .venv/bin/python -B research/order_engine/paper_due_durable_catchup_v1/campaign.py
```

A new run has fresh process IDs and a fresh store UUID. No service is installed or left running. For testing, `watch` performs a startup scan, then accepts explicit stdin ticks from a local supervisor. The optional `--retain-new <new-directory>` on the campaign preserves that run’s independent images; it refuses an existing output directory.

**Limits and next decision:** this is one scoped UTC one-shot reminder over one pinned still-open source, restored on a real restart. It does not demonstrate a production always-on scheduler, wake delivery, power-loss/backup anti-rollback, arbitrary mutable agendas, recurrence/DST, authenticated users, cross-host failover, or multi-scope fanout. A production owner must bind live obligation versions and revisions, explicitly choose a timezone/reminder rule, persist acknowledged occurrences in the authoritative scheduling lifecycle, and arrange process supervision. No economic effect or notice follows just because time passed.
