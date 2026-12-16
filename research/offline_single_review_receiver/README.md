# Single-review receiver (synthetic, opt-in)

This is a read-only leaf candidate for one newly enrolled pending review. It
derives a display directly from measured pickup stdout, not a precomputed view.
It does not change the independently reviewed two-case rehearsal. No historical
excerpt is displayed, and a foreign or unverified answer includes no scope,
job, notice, evidence, or input bytes. This is **not** a protected host or
end-to-end rollout, and no result authorizes an action.

## Entry point and trust model

From the repository root:

```sh
python3 -B -m research.offline_single_review_receiver.receive \
  --run-id RUN --enrollment ENROLLMENT --enrollment-sha256 TRUSTED_ENROLLMENT_PIN \
  --observation OBSERVATION --observation-sha256 TRUSTED_OBSERVATION_PIN < pickup.stdout
```

Canonical JSON is UTF-8, sorted compact keys, no duplicate keys, no final LF
except stock pickup stdin and display stdout. Fields are exact.

- Stable `og.single-review.enrollment/v1`: issuer; tenant/book/generation
  scope; exact review, pending job and notice; current cut (scope, sequence,
  head, tick); expected scoped **source receipt digest**; and two authorized,
  ordered dependency/decision identities (sequence, claim, arrival, producer,
  kind and original source text). The trusted job record supplies known source
  identity and integrity, not the current disposition, display bytes, or
  future pickup wire. The same enrollment can yield verified or unavailable.
- Separate `og.single-review.observation/v1`: upstream observer's issuer,
  run, enrollment digest, positively observed scope, fresh current cut or
  null, and digest of **actual** pickup bytes, including LF. Build this
  observation after independently observing the trusted pipeline; never
  import it from candidate input or claim that hashing an arbitrary frame
  authenticates it. The prototype takes the observer file identity and pin
  from a trusted local invoker. The two pinned files are integrity roots
  only under independently controlled provisioning; this package does not
  implement that custodian, signing, trusted clock, issuer, trusted named
  scope observation, or replay/spend ledger. Do not let the operator or
  the untrusted producer choose either digest or reuse a run ID.
- The receipt and both UTF-8 source spans are validated independently before
  showing current evidence. A matched pending unavailable response or
  no agreeing fresh cut yields `CURRENT_EVIDENCE_UNAVAILABLE` with no
  stale substitution. `FOREIGN_SCOPE` requires a trusted, same-enrollment,
  same-run observed foreign scope with matching actual bytes; a malformed
  response or ambiguous refusal by itself proves no foreign scope.
  `WITHHELD_UNVERIFIED` is neutral, exit 2. Other three valid outcomes
  exit 0, which indicates a classified display only.
- This command never invokes pickup, OpenCode, a model or a network; no DB,
  browser, order, notification ACK, write-back, fallback or automatic retry.
  The standalone fixture simulates trusted input files; no authenticated
  observer or live transport has been qualified. Exact wire and cut checks
  neither prove unchanged storage between endpoints nor protected host approval.

Author CLI checks:

```sh
python3 -B -m unittest -v research.offline_single_review_receiver.test_receive
```
