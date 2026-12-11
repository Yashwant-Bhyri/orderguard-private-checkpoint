# Inert attempt deadline model

Based on reviewed assembly `5343b8db846a94c6bd4e025f0bb214b2d214f816` and
[the P3 source-only deadline handback](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7631229046).

Run with `node --test research/offline_operator_deadline/deadline.test.mjs`.

The trusted owner samples an injected monotonic integer millisecond clock at
acceptance, before queueing. The deadline includes queueing; stage time is
`min(remaining owner time, enrolled stage cap)`. Each stage has its own
exact identity, lane-specific order, and ceiling. Start, finish and the
final timing admission independently compare the clock with the applicable
cutoff. Reaching a cutoff is late. The earlier deadline wins if observation
is delayed across both; ties belong to the owner. A delayed timer callback
cannot permit publication. A failed or regressing clock stays unusable
within this owner.

`commitTiming` means only that a same-attempt, correctly ordered progression
was submitted before the deadline. It does not validate output, source,
publication state, a foreign refusal, or teardown; a real release must
combine the timing decision and separately trusted candidate in one
same-attempt publication gate, without a check-to-use gap. Cancellation,
missing/untrusted stage output, and observed expiry are different reasons.
The owner must continue to own the deadline when crossing a process boundary:
the returned stage budget is a bounded local handoff, not a renewable
deadline or a timestamp to compare across unrelated clock domains. The
inert tokens are JavaScript identities, not cross-process attestations.

Attempts cannot be retried within the owner instance, including after a
cancel, unknown failure, or expiry. Even a timing-admitted run must have an
independent complete cleanup observation before any next enrolled case.
`confirmCleanup` injects that observation in fake-clock tests; the token
and string are neither custody evidence nor durable launch enforcement.
No real child, subprocess supervision, clock portability across hosts,
storage recovery, fixture preparation, host authorization, or default
is implemented or exercised here.
