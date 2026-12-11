# Offline synthetic review: private evidence draft

The public frame is the operator's result, not the review record. Private
evidence must survive disposal of launcher scratch, without adding diagnostics
to that frame or granting the launcher any authority. The serializer is not
wired; an output from it is a collection of observations, not acceptance.

## Who controls what

- The custodian separately authenticates the exact case/run and plan plus final
  inventory digest. The parent must not obtain these claims from the offered
  plan, child stdout, or colocated scratch.
- The approved operator's supervising parent owns capture, process-instance
  identity (not PID alone), limits, and wait/EOF evidence. Role stdout is
  evidence, never trusted metadata. The parent verifies ingress/egress
  linkage, chronology and each expected disposition separately; this format
  does not verify them. A supervisor can report two distinct role events for
  the same actor without inventing another process. The foreign transport
  control takes only callback and recipient; other roles are not applicable
  rather than empty observations. The manifest must bind this exact
  topology independently. Unobserved or truncated stages cannot be filled
  with dummy rows. This serializer always labels its bytes observations_only,
  even when all role slots are structurally present. It does not yet serialize
  interrupted captures as a separate format.
- The parent checks protected inventory before and after and links an
  independently verifiable teardown record after closing spawning. Missing,
  unknown or residue teardown is not acceptable completion. A valid-looking
  digest is only a link; the reviewer must check the actual record.
- Future transport must be a private parent-owned, bounded capability to the
  independently named custodian/reviewer, separate from stdout and scratch,
  unavailable to children. No child-supplied destinations or inherited sink
  descriptors. If private handoff is required and no approved sink is
  ready, do not start. Do not equate bytes written with reviewer receipt.
  Failures must not be silently discarded or marked complete. Preserve failed
  observations, if approved, as explicitly incomplete observations.
- Retain raw bytes privately only under an approved access/retention rule;
  publish screened verdicts, exact package pins and scoped digests only.
  Never commit real receipt bytes. The privately observed receipt must still
  be bound to an independent acceptance oracle, not a self-attested result.

The configured per-case scratch base and every nested temp directory must be
bound to approved case roots. Runtime capture, cutoff, private persistence,
real teardown, host identity, preparation, and execution approvals are all
outstanding. Current tests exercise only in-memory synthetic records.

## Private delivery acknowledgement prototype

The already-authenticated supervisor selects the reviewer and starts exactly
one bounded offer over the exact private receipt bytes. The reviewer verifies
length and SHA-256 on the received private bytes *before* acknowledging. The
supervisor then matches exact run, challenge, digest, byte length and directly
authenticated peer. The in-memory one-use guard is
`reviewer_ack.ReceiptAcknowledgement`; closing or expiry refuses later ACKs.
No bytes, challenge or per-run private state goes into browser payloads, CLI
output or Git. The supervisor must persist any separately approved delivery
fact if restart recovery is required; this class itself supplies none.

The prototype does not implement a channel, peer authentication, data sink,
reviewer identity provisioning, durable retention, acceptance or host
authorization. Do not use it with an identity copied from the offered receipt.
