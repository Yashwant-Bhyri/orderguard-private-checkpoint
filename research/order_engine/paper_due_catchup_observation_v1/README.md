# The alarm was acknowledged; the work was not marked done

For one scoped paper duty, B1, a live fixture watcher checked before the deadline and found nothing due. Its own controller killed and reaped it (SIGKILL, return −9). Both the original closed store and the store copied while the watcher was down are byte-identical. The measured wall-clock interval between reap and restart preparation was 151 ms; a **fixture clock** crossed the Feb 3 09:00 deadline in that interval. This is not evidence of a host being down for days.

At Feb 4 10:00 simulated UTC, the fresh startup first recorded the missed attention item. That is 25 simulated hours after eligibility, **not** an event discovered on Feb 3. Another process offered that same ID while it was still unacknowledged. Local acknowledgement suppressed a subsequent offer; the source bookkeeping file containing the original 60-unit lookup duty and its separate owner-notice duty was unchanged. Wrong scope, incarnation or occurrence did not acknowledge it.

**Who saw what:** the builder's controller, not this independent reader, observed the real worker, kill and reap. This observer checked the printed live PID against the recorded kill and the distinct success-process PIDs, pinned and inspected the actual sequence of controller operations, byte-compared the closed files and correlated their frozen facts. It did not launch another writer. The captured runner uses a one-shot due rule: it has no expiry, direct owner-delivery receipt, scan exactly at the due boundary, automatic OS respawn or production scheduler. The physical row/ACK review is a separate lane.

Replay this audit only, from the repo root:

    /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' .venv/bin/python -B research/order_engine/paper_due_catchup_observation_v1/check.py

[Before contract](expected.md). [Read-only witness](witness.json), SHA-256 `5ade50c5a54e6ce93e33ab3f5be4242facb3954492c58b4609ba3180dab9a10b`. [Sole producer capture](../paper_due_durable_catchup_v1/observed/capture.json), SHA-256 `9e617b672c15cc69a96a221fbc801ac636699ce54c11643aa93783ecfcb104cc`.
