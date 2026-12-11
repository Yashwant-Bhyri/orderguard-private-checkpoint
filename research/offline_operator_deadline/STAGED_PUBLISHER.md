# Inert staged verification and timed exposure

```sh
node --test research/offline_operator_deadline/staged_publisher.test.mjs
```

This slice composes the unchanged `createPublicPublishSeam` and
`createInertFinalPublication`. The real public bytes parser, renderer,
per-epoch projection admission, exact wait/EOF checks, offer/take rules,
and independent cohort closure all run. The original seam sink is
internal scratch memory, never the operator reader. Its synchronous
receipt means only that the original seam verified the stage and read
back its hidden memory. It cannot itself expose evidence.

The adapter mints a local handle after admitting one attempt and binds
it privately to exactly one timing token and seam epoch. A staged
candidate must be the exact candidate the original seam has released in
that epoch. The adapter copies all four literal renderer rows in their
original order and preserves each accepted span up to 4,096 characters.
It binds the frozen copy privately using a short marker rather than
turning those rows into a second protocol frame or shortening them.
The continuity marker means accepted staging under injected coverage and
projection observations, **not** authenticated live stock continuity.

The owned final reader sees the validated snapshot only when the exact
private marker commits through the queue-inclusive owner deadline
with every enrolled timing stage complete. Validation, candidate copy and
all callbacks precede the final owned flip. No external sink, readback
callback, renderer, or blocking step runs between the final clock
check and that in-memory visibility. Early hidden stage verification
does not permit a post-cutoff commit. A late, wrong-epoch, cancelled, or
coverage-withheld staged result cannot replace the reader's view.

A new acceptance still requires a terminal timing result, a released or
revoked closed original cohort, and independent cleanup confirmation.
Historical coverage loss recorded by the original seam halts any future
publication and admissions. Retirement or retraction of already exposed
snapshots is a distinct contract, not modeled or promised here.
The independent authorities are local test ports; injected observations
aren't physical evidence. No host, launcher, physical sink, browser,
stock process, retirement scheme, or default was changed or tested.
