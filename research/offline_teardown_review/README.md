# Offline teardown observation classifier

`classify(expected, observed)` is a pure standard-library function. It returns
only `CLEAN`, `RESIDUE` or `UNKNOWN` with `authorizes_action=False`. It does
not inspect the host, scan or terminate processes, remove scratch, issue
receipts, retain inputs or decide whether a run or cleanup is authorized.

The trusted caller supplies the independent invocation/run/seal/scratch
binding and a separately trusted observation for that exact invocation. It
must attest that spawning has closed, that the final observations follow
that boundary, and whether lifetime coverage includes every root and
descendant, including detached descendants. It separately supplies explicit
no-launch proof when nothing launched. Process identity is an opaque boot
identity plus PID and instance start identity, not PID alone. Scratch is the
approved object identity, not a reusable path. These are input requirements,
not facts this code independently establishes. Do not populate them from
offered records alone, launcher output, timeouts, kill requests or cleanup
requests. Scratch GONE must represent independently observed absence of the
approved disposable object, not just a successful delete return.

- **CLEAN:** exact binding, closed launch, complete lifetime coverage, every
  observed process accounted for once and gone (or independently verified
  no launch), and exact scratch identity observed gone.
- **RESIDUE:** exact binding and closed launch, with positive evidence that a
  recorded process instance or the exact scratch is still present. Unrelated
  missing observations do not erase that positive, but invalid bindings,
  malformed records, duplicates or contradictory claims invalidate the input.
- **UNKNOWN:** insufficient coverage or data, wrong binding, ambiguity, or
  malformed input. Empty observations alone never earn CLEAN.

Input records are immutable; at most 256 launched and 256 final rows are
accepted. The evaluator consumes one final state per process. If retention
or capture truncated any rows, the caller must not assert complete coverage.
No operator card or outcome participates in classification.

Only new inert tests, from the repository root:
`python3 -B -m unittest -v research.offline_teardown_review.test_check`.

P4 owns trusted observation, retention, capture scope, cleanup, actual
integration, and approval. This component is not evidence of real teardown.
