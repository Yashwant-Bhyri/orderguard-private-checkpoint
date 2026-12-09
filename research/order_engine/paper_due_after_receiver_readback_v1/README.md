# Did restoring the paper receiver resolve the right duty?

**It supplied enough evidence to mark one review complete, not to mark the separate owner notification sent.** The original 60-unit paper request was held. During the outage both independently stored duties were still due February 3; a February 4 read showed the review one day overdue and no available current order list. The deadline did not restart.

| At the read | Receiver | Native bookkeeping |
|---|---|---|
| Before disruption | The 60-unit original was held; no local execution receipt yet. | Both duties open. |
| Due, then overdue, disconnected | Required receiver read unavailable. No stale session quantities substituted. | Both duties still open with original due date. |
| Restored, wrong candidate | Genuine signed 40-unit fill for *another order in the very same book*. The 60-unit request no longer appeared in the open-orders list. Neither fact proves the required review. | Both duties open. |
| Restored, correct candidate | A signed 60-unit local original on approval at native event 3 matches the enrolled book/incarnation, exact request and material fingerprint. | The before-read still lists both open. The run then recorded B1's bookkeeping closure and linked that event. |
| After prior closure | The same signed occurrence remained readable. | B1 closed; B2 unchanged and still due. Owner delivery and economic discharge are unestablished. |

`check.py` performs **no writes or dispatch**. It independently reopens two pinned native accountability files, uses the prior independent Python original-signature verifier and immutable native snapshot projection, and reads the public account and individual duty views. For each of six stages the public agenda agrees with the operator's captured one. In each disconnected stage a deliberately populated stale cache remains invisible. A structural diff of the two complete saved bookkeeping objects finds only B1 status, close time and resolution changed. The resolution points to the independently verified native event hash. These are before/after snapshots, **not** an authenticated append-only log of every intermediate event. The expected B1-to-order association was explicitly provided for this synthetic case: the bookkeeping schema itself has no signed or typed foreign key to an economic occurrence. Wall-clock scenarios and native simulator times are not an independently synchronized clock.

Run with the existing local dependencies, from checkout root:
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' .venv/bin/python -B research/order_engine/paper_due_after_receiver_readback_v1/check.py
```

[Observed verification](observed.json) SHA-256: `563855d4117d9198cd606808a8df5deae87c933b3525f46e83be6d76a5a319d2`. Scope: one fictional isolated paper book, two local duties. No scheduler uptime, venue fulfillment, current live account, or notification delivery claim.
