# One original / one receiver: stitched evidence receipt v1

Frozen acceptance before inspecting the stitched run. Scope is one closed, fictional paper rehearsal. The transport attempt is a local handoff, not an exchange send. A possible receipt at the receiver and a message delivered to an owner are different events.

| Stage | Required observation | Never infer it from |
|:---|:---|:---|
| Before handoff | Caller anchor was available from committed storage before passing the request to the simulator. | A read made only after a fault. |
| Handoff count | Exactly one invocation of the local proposal transport for this run. | Number of rows in storage. |
| Reply loss and caller exit | Deliberate loss of normal reply after the handoff; observed abnormal caller outcome. | Seeing the words “unconfirmed” or failing to find a response. |
| Fresh lookup | A distinct process recovered the original scoped identity, then performed a read-only lookup against the same enrolled receiver generation. | Same ticker/account, same process, successful lookup against another snapshot. |
| Disposition | A scoped paper row read from that receiver **or** an explicit unknown if no admissible row. | A public submit response, old pre-existing fixture, aggregate count, or an assumption that unknown means rejected. |
| No resend | Transport count after first boundary and across fresh read: bounded observed total remains one; zero additional attempts. | Silent logs, a lookup result, or a claimed attempt budget. |
| No owner delivery | Closed/run-wide owner-send surface accounted for with zero calls (or a verified disabled path), not just an unacknowledged draft. | Absence of a delivery receipt outside that observation window. |

Only events bound to one invocation, scoped original and receiver generation, with pinned local capture provenance, may be joined. Distinguish source evidence (what the runner actually observed) from checker-contract controls (invented events, never product results). Do not expose keys, reports, legal identities or provider logs. Missing observations are **not measured**, contradictory evidence is **fail**, and a supported check is **pass**. Report exact denominators. A safe unknown disposition is separately labeled: it is not positive paper-record recovery, global proof of absence, or external delivery/settlement. A future paper transport and an owner channel must each be instrumented before transferring these conclusions to an open system.
