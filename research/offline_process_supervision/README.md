# Inert per-run lifetime barrier

A portable, pure state machine for the narrowly mapped offline operator topology on base 6fd65d000eaa7c6ba13f5713841540ddd12a7c3b. It does not start, signal, await, interrogate, or discover a process. Nothing calls this module from any launcher or UI. This is a policy reference, not a process manager, macOS containment proof, authority gate, custody system, or cold-start approval.

## Exact cohort

| Role | Expected immediate parent | Expected session instance |
|---|---|---|
| Launcher | External supervising owner | Launcher |
| Stock witness | Launcher | Launcher |
| Pickup | Launcher | Launcher |
| System One | Launcher | Launcher |
| Network-denial probe | Launcher | Probe (distinct) |
| Native/OpenCode host | Launcher | Native (distinct) |
| Configured MCP tool | Native host | Native |
| Callback bridge | Native host | Native |
| Recipient | Callback bridge | Native |

Pickup follows the reaped stock witness. The System One child, denial probe and native host each similarly follow their reaped predecessor. The configured MCP role must be seen before the callback bridge. The table is a proposed exact contract for the pinned source path, **not** proof of all actual OpenCode children or its platform topology. If an exec helper creates another process instance, the immediate parent differs, there is an additional session, or any descendant cannot be observed, this contract cannot attest that run. The supervisor has to report incomplete coverage rather than omit a role or infer clean from an empty group.

## Trusted interfaces and release

- The owner mints a fresh opaque epoch; can synchronously revoke it and discard buffered output; and may consume one eligible output at most once. It cannot add lifecycle proof. A successor cannot open while the active epoch is unconfirmed, or before the clean non-revoked epoch is either consumed or explicitly revoked.
- The supervisor port accepts ordered start/reap observations bound to that epoch and exact opaque process-instance, parent, and session references. Its result offer ties to that recipient instance; content validation is the upstream adapter's responsibility. No numbers, PID/PGID fields or lookup-derived numeric identities are accepted as references. A terminal event from the wrong instance cannot certify the right instance. An observed late start after revocation may need to be drained, and is **not** permission to launch. An authenticated conflicting same-run observation poisons eligibility; duplicate known facts never add roles. Old-run observations cannot be used as new-run evidence.
- A separate coverage port must attest every exact process instance reaped and each absent mapped role individually proven never started in a revoked run. The attester then makes a fresh one-use seal asserting complete spawn-to-reap coverage, closed spawn doors and closed inherited descriptors. Seal and matching individual observations are both mandatory. No missing or invisible child is represented as never started. Authenticated discovered coverage loss blocks any future release/replacement, even when noticed in a previously closed epoch; it cannot retract already returned bytes.

A future adapter is responsible for keeping the three ports in their distinct trusted contexts, deriving instance references from demonstrably owned process instances, and authenticating the independent attester before invocation. JavaScript reference equality identifies injected capabilities; it does not authenticate arbitrary objects from callers or certify an OS process. Retain a generation-bound creation/exit record for all real roles and permitted descendants, explicit closure conditions, and a trustworthy channel for reporting observer loss. No timers, operating system handles, IPC, signal sending, persisted state or cross-restart deduplication are implemented here. If these prerequisites cannot be proven, release and successor are not allowed. No status is a public evidence disposition.

## Only inert tests

    node --test research/offline_process_supervision/test_barrier.mjs

The ten tests use fresh in-memory references only. They include ten cancellation cuts, late-start cleanup, a cancellation after seal, duplicate and stale events, wrong relationships and instance/sessions, missing/contradictory coverage, distinct independent closure, and single-use output. They do not exercise the existing owned intake, official launcher, signals, host, sandbox, OpenCode or any prior suite.
