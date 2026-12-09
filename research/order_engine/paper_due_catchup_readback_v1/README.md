# Did restart rediscover one missed review, or create a second one?

**One missed review was durably identified. No owner notification or obligation closure followed from its local acknowledgment.** This is a read-only inspection of the existing builder's isolated paper run, not another scheduler, simulated author or delivery attempt.

| Physical checkpoint | Identified attention rows | Local acknowledgments |
|---|---:|---:|
| Before shutdown | 0 | 0 |
| Past the reminder time, still stopped | 0 | 0 |
| First restarted scan | 1 | 0 |
| After local acknowledgment | 1 | 1 |
| Final restarted scan | 1 | 1 |

The pre-stop and stopped database images were byte-identical. The source had **two** open duties with date February 3, 2030. Only the execution-review duty B1 was enrolled for a 09:00 UTC attention occurrence. Its due date is not a timestamp; 09:00 comes from the reminder rule. The runner first identified it the next day at 10:00 UTC, 25 **simulated hours** after eligibility. The next startup before acknowledgment re-offered the *same ID*. A local acknowledgment was recorded five minutes later. After another startup there was no pending reminder, yet both B1 and the separate B2 owner-notification duty still read open.

**Why both clocks matter:** re-reading the final ledger at the old eligibility time and old knowledge cutoff finds the due rule, not a historical queue entry. At the first restart's serial cutoff it finds the pending attention item, even if replayed after acknowledgment. Only the later acknowledgment cutoff returns locally acknowledged. These are due eligibility and separate observation/commit semantics, not an independently certified clock pair: the fixture used the same synthetic instant for observed and recorded, plus an ordered SQLite sequence. Process death/reaping was observed in the builder’s pinned controller log, not inferred from the row contents.

**How verified:** `check.py` opens five pinned SQLite images read-only, checks integrity and foreign keys, reads the physical enrollment, complete occurrence rows and history at each cut, recomputes the stable occurrence identity from scope, installation, original duty-image digest, exact item, rule and eligibility. It also verifies the intact two-duty source against its separately pinned earlier file. The captured wrong-scope, wrong-generation and wrong-ID acknowledgments were refusals; a second read of the final rows cannot assign this occurrence to the sibling. Updating a reminder's local acknowledgement does not prove fulfillment, contact, delivery or payment. This is a single local private installation, not global exactly-once semantics or evidence of real downtime lasting 25 hours.

Run from the checkout root (no providers, network, subprocess writer or live scheduler):
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' .venv/bin/python -B research/order_engine/paper_due_catchup_readback_v1/check.py
```
[Verified result](observed.json) SHA-256 `586d3ac3afaf4d08eb1341be8f990633cccf183d2931bb1cd857c93e7d23cee1`. See the [criteria](EXPECTED.md) frozen before the source run was examined.
