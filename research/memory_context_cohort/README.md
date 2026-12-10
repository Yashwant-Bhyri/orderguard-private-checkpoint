# One scoped source snapshot for a cohort of required-context readers

The individual [required inbox](../memory_required_context/README.md) is the functional reference: a reader of an exact historical receipt may need notification if producer-declared evidence it actually depended on goes away. Optional relevance is independent. Running the reference individually also rechecks the same complete source prefix for every reader. This opt-in host operation shares that physical check without sharing consumer authority, treating different decision roots as interchangeable, or introducing a ranker into mandatory invalidation.

- One exact-pinned host roster groups subscriptions by their enrolled physical book + generation. Each healthy group opens its existing SQLite writer **read-only**, enters one snapshot, checks the actual publication frontier, and runs the bounded hash-verified prefix scan once. The count reported by the CLI is the count of actual `Store._prefix` calls, not roster math; a publication that is unavailable before the scan contributes zero.
- Each exact archived receipt reopens against that same verified prefix and its actual receipt row. The reader's own prior/current required closures are compared using the original route's source projection and declared edges, with both committed and effective time preserved. The old cut and scope still require exact enrolled proof. An internal bounded cache shares prepared heads for equal cut pairs, not outcomes across unrelated roots.
- The snapshot closes before per-consumer writes. We then reuse the original locally durable inbox, notice-ID and acknowledgment semantics. No source text, packet, replacement advice, delivery proof, or permission to reuse a prior receipt appears in the output. Failure in one consumer or publication group does not turn uncertainty into evidence and does not stop unrelated healthy groups.

## Explicit host entry point

Create separate files under a host-controlled roster directory and retain all pins independently. Example cohort configuration with one existing subscription:

```json
{
  "schema": "og.memory-context-cohort.enrollment/v1",
  "layout_sha256": "EXACT_HOST_LAYOUT_PIN",
  "consumers": [
    {"subscription": "reader-a.subscription.json",
     "subscription_sha256": "EXACT_SUBSCRIPTION_PIN",
     "inbox":"reader-a.inbox.sqlite"}
  ]
}
```

```sh
python -B -m research.memory_context_cohort.cli observe \
  --layout layout.json --cohort PRIVATE/cohort.json --cohort-sha256 EXACT_COHORT_PIN --effective-tick 9
```

Each subscription and inbox filename is a single local segment with a dedicated role. The roster has at most one enrollment per consumer and shard. A host-authorized refresh is an exact new archived receipt and inbox registration; it never clears the old acknowledgment record. Consume or acknowledge a notice with the existing `memory_required_context.cli inbox|ack` command and exact single-subscription pin.

`COHORT_OBSERVED` means every member's observation completed. `COHORT_PARTIAL` exits 2, preserves successful group/member decisions, and names members whose observation or write was unavailable. A bad roster, pin, or unenrolled layout route is `REFUSED`, exit 2, before any inbox mutation. Output includes scoped group health, observed frontier, actual scan counters and redacted per-member verdicts in roster order. This is observation, not a lease. If the source progresses after a snapshot, its result is still tied to the reported old cut; a later poll must verify again.

## Boundaries and check

Bounded by 512 local subscriptions, 128 physical book scopes, 4,096 verified source events per group and 64 known publication frontiers per shard. No cross-book atomicity, distributed delivery, scheduler, load/throughput guarantee, account isolation, or rollback resistance against the administrator. A local filesystem and cooperating producer/harness are assumed. The optimization cuts prefix scans, not all per-reader work: receipt retrieval, closure evaluation, and durable inbox writes remain. No legacy MCP, writer/publication defaults, providers, or execution authority change.

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  /path/to/pinned/python -B -m research.memory_context_cohort.verify
```

This local subprocess check exercises two physical scopes and four actual stored subscriptions. One unpublished group performs zero prefix scans and gets no inbox. Each published group scans once. Later, only the two dependent consumers receive the effective-time expiry at the **same** committed frontier; the other book's matching claim is unaffected. Every result again matches the single-subscription reference, and retries return the exact pending notices.
