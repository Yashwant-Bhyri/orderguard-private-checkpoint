# Proposed first capture: completed-empty vs. missing coverage

**Decision packet only. Not approved, enrolled, implemented, or run.** [The artifact check](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7615521381) found no qualified issuer or saved swept-domain evidence. This proposal gives a future fixture owner a small, inspectable scope to accept or reject. It neither reopens P3's proposal nor assigns P2 another criteria pass.

## Scope proposed for an owner decision

One disposable offline synthetic catalog, one book generation, one pending review job, and one notice. No host/network access, application changes, use of existing customer records, or later-arrival processing. These names are candidate fixture labels, not enrolled IDs:

| Field | Proposed value |
|---|---|
| Tenant / book / generation | `witness-demo` / `meter-a` / `g1` |
| Review / job / notice | `review-01` / `pending-01` / `notice-01` |
| Exact proposed predicate | Within that scope, select records with kind `calibration-certificate`, key `meter-17`, and `valid_from <= 12 < expires_at`; typed predicate revision `certificate-active-v1`. No result limit, semantic fallback or secondary search. |
| Proposed closed-domain member labels | `m01`, `m02`, `m03`. `m01`: matching kind/key, expired at tick 12; `m02`: right kind but wrong key, valid at tick 12; `m03`: wrong kind, right key, valid at tick 12. These candidates all belong to the same enrolled book and must be accounted for before filtering. |
| Frozen before any capture | Fixture/source revision, all three exact member identities and bytes, catalog digest, prior sequence **and head**, canonical request/predicate bytes and digest, and the exact enrolled pending-job/notice binding. None is represented here as frozen. |

## One decision, separate responsibilities

- **Approval:** Yashwant as project owner and the accountable host/fixture owner if different must explicitly approve the exact isolated scope. An approval of this text alone does not enroll a catalog or authorize a build or run. No operator, scoped issuer, or reviewer is appointed.
- **Enrollment:** the accountable fixture owner freezes membership outside the query path, independently of the operator's observed output. A code author or query result cannot declare enrollment complete. The assigned issuer must be trusted for this synthetic fixture and receipt type only, not for a native Memory host.
- **Capture and acceptance:** a named operator obtains a same-invocation start, successful completion, predicate outcome and evaluated member identities from the actual execution boundary. A separately named non-author reviewer gets the sealed enrollment independently and reconciles it to observed visitation and outcomes. A reported count or comparison against logs from another run is insufficient.

## Reviewer decision table

| Independently observed situation | Required disposition |
|---|---|
| All three exact members inspected at the frozen cut; no matches | Eligible for one scoped completed-empty receipt, conditional on approved issuer and exact binding. |
| Still reports zero after skipping `m03`; records `m02` twice so the raw visit count remains three | `UNAVAILABLE`; no receipt. |
| Separately enrolled positive control makes `m01` valid at tick 12 | Match; no completed-empty receipt. Distinct frozen digest for this control only. |
| Wrong trusted head, membership/identity mismatch, timeout, or unbound job/notice | Withhold; no receipt and no current evidence. |

**Next owner:** P4 holds the decision packet; do not schedule capture until the exact scope and role assignments are recorded. If complete independent enrollment or execution-bound visitation cannot be observed, stop at unsupported. No hint, ACK, order, write-back, action authority, default, native join, P1 timing, or paper PR #13 change is part of this packet.
