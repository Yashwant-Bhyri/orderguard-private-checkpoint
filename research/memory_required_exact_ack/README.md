# Exact local acknowledgement across two pending cuts

Research only, on base `39f0a73f09986816a57126877ae922456b0f7018`. Use a fresh fictional source scope, an exact archived prerequisite, and two separately enrolled consumers of that original receipt. Each of two real corrective frontiers must be explicitly published before a stock observer queues anything. The target consumer observes both frontiers; its sibling observes only the newer one. Do not rerun any cohort or process-loss test.

Freeze these invariants before execution:

- The two target notices are valid, separate cuts and pending. The sibling has its own pending notice for the newer cut, bound to the same archive and scope but a different consumer.
- A fresh stock `ack` process receives only the exact newest target ID. A fresh stock `inbox` process and independent raw SQLite read show only that notice acknowledged. The older target notice stays pending and the sibling is unchanged.
- Repeating the exact ACK returns the same acknowledgement with no additional state or byte change. A valid-shaped but absent ID and the genuine sibling ID both return fixed refusal when used in the target inbox. Both inboxes remain byte-identical to before the refused calls.
- No ACK authorizes action, evidence reuse, consumed-model context, or delivery to another system. The current read remains superseded with no proof; the historical archive is byte-exact. No source, publisher or enrollment mutation occurs during ACK tests.

Reproduce in the repository fixture Python under a network-denied local disposable directory:

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  python -B -m research.memory_required_exact_ack.verify
```

Compare stdout to [observed.json](observed.json). Event IDs are verified exactly in each run, then omitted from the portable receipt because a fresh layout binds physical inode identity. All writes remain on synthetic local input files. No stock implementation, default, provider or production use.
