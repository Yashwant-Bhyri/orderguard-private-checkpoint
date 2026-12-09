# Order risk cell | C04 admission + C05 paper outcomes

**2026-12-09 | Round 1 source trace complete. Round 2 local probe complete. Integration not started.**  
Lead: Bud’s second-component lead. Scope: internal risk accounting, not investment advice, portfolio strategy, broker access or live orders. Checkout: isolated Bud worktree, base `28714a04` plus local overlays. No original-worktree edits. Separately owned fixtures may evolve; this note does not grade their quality.

## Founder brief

Three agents can each propose a reasonable order while collectively exceeding an owner's cap. On one paper calculation, the Python controller correctly kept the third order out. Missing confirmation did not create more room, and a partly filled order returned only its unfilled remainder when cancellation was confirmed. **The unresolved question is whether that promise holds across the actual boundary between components**, after delays, restarts, and concurrent decisions, without blocking a good order unnecessarily. An approval, a reservation, and a fill are different facts. This lane can settle the receipt and scoring contracts independently of Memory. No founder decision needed now.

## Round 1: trace the current paths; do not mistake neighbors for one system

| Surface | Relevant code, verified by reading | What this is *not* evidence of |
| --- | --- | --- |
| C04 signed control | [AdmissionController](../../../python/orderguard_autonomy/admission.py): `admit` under ledger lock; compiled signed constraints; validate version, signature and agent intent; compute directional exposure across working states; allow records a reservation. Some predicates treat a proven risk-reducing order differently: test that explicitly. A controller review HOLD reserves nothing; approval calls `admit` again. The executable HOLD branch differs from the module header. | Not a multiprocess commit guarantee, and not evidence that signed scope was revalidated by a real venue. |
| C04 stateless rule path | [OrderGate](../../../python/orderguard_guard/gate.py): `portfolio_reasons` accepts filled positions plus caller-supplied held buys/sells and trusted price. Missing optional held quantities can mean zero. | A rule evaluator does not discover every in-flight reservation; an incomplete snapshot is not a complete account. |
| C05 modeled lifecycle | [state](../../../python/orderguard_autonomy/state.py): `WORKING`, `project_bounds`, `apply_event`, `reconcile_events`. An uncertain order remains working; partial fills add the delta to positions and reduce order remainder. [Controller](../../../python/orderguard_autonomy/admission.py) `on_terminal` / `reconcile` settle reservation/escrow. Omitted submitted/uncertain orders may be rejected when the caller marks the broker list complete. | `complete=True` is not a proof of authoritative scope, coverage or cutoff. An active-orders-only list cannot prove non-arrival or no fill. A full original escrow reservation can remain through partials until settlement: envelope arithmetic is not the same as available cash or unencumbered escrow. |
| Native paper receiver | [ReceiverCore](../../../receiver/core/receiver-core.ts): accepted paper orders are recorded as filled or held; step-up held counts in budgets. Commit checks persisted revocation, active policy revision, expiry, idempotency and caps in a SQLite write transaction. [Ledger verifier](../../../receiver/core/ledger-verify.ts) checks the ledger representation. | Its `filled/held/cancelled` row vocabulary is not asynchronous exchange delivery. Do not reinterpret immediate synthetic fills, or cancellation of a **local unsent** approval, as terminal venue evidence. Native step-up HELD is **not** the Python pre-reservation review HOLD. |
| Outcome claim | [Accountability](../../../python/orderguard_guard/accountability.py): `check_message` compares checkable owner-facing claims with its book; the Order view has a small status vocabulary. | The ability to catch “pending as done” does not authenticate the underlying source or represent every asynchronous state. |
| Evaluation | [Benchmark label](../../../python/orderguard_autonomy/bench/run.py) `_true_label` uses already arrived, new, same-side paper orders plus filled positions; [auditor](../../../python/orderguard_autonomy/bench/audit.py) audits realized fills. [Existing admission tests](../../../python/tests/autonomy/test_autonomy_admission.py) include a single-process threaded cap check. | Fills alone miss unsafe admissions that never filled. Neither evaluator, by itself, demonstrates truth for every admitted in-flight reservation at each decision cut. Existing threaded test was read, **not re-run** for this note. |

Local product requirements: [C04](../../prd/digests/C04_order_path.md), [C05](../../prd/digests/C05_what_happened.md), [assembly plan](../MASTER_BUILD_PLAN.md). No public/vendor search or actual adapter access in this discovery pass.

## Round 2: one no-network, no-model source-path probe

Executed in an initially empty temporary directory with bytecode writing off; imported Bud's existing `autonomy_helpers`, used its synthetic signing keys, fixed clock, and `model=False`. No socket, real resource, trade, repository fixture edit or credentials. Used one controller, one instrument (fixture NVDA), $100 fixed mark. Start: 100 filled units; 200-unit issuer cap. Three agents each request a buy of 50. All actions sequential, one synthetic account. Results are output of the current controller, not calculated by the test-suite writer.

| Actual cut | Confirmed units | Worst-case long units | Outstanding reservation records |
| --- | ---: | ---: | ---: |
| Two allowed, third refused | 100 | 200 | 2 |
| First sent, unknown, empty **incomplete** venue snapshot | 100 | 200 | 2 |
| Partial receipt for cumulative 20/50 | 120 | 200 | 2 |
| Same partial received again | 120 | 200 | 2 |
| Terminal cancellation with cumulative 20/50 | 120 | 170 | 1 |
| Same terminal received again | 120 | 170 | 1 |

Full in-process state after folding **14** original log events equaled live state. This means duplicate reports did not change the economic position here; it does **not** mean they generated zero events. Includes no process restart, true parallel write, cancel-request event, signed venue receipt, multi-account/currency limits, native adapter, completeness watermark, independently scored blind fixture, release bound or performance guarantee.

Reproduction sketch: from an empty scratch directory, use the fork's venv and `PYTHONPATH=<fork>/python:<fork>/python/tests/autonomy`. Create `make_controller(make_contract(**{"autonomy.review_above_usd":20000.0}), model=False)`; `admit(req(ctl,"a1","NVDA","buy",100))` and `on_terminal(id,L.FILLED,100)`; admit 50 per a1/a2/a3; on first new ID submit, mark UNCERTAIN, `reconcile([],None,complete=False)`; twice reconcile a single status dictionary with that ID, status partially_filled, cumulative filled 20; twice repeat status canceled, same quantity. Compare `project_bounds(state,"NVDA")`, working reservation count and `replay(ledger.store.entries) == ledger.state`.

## Contract needed for the next lane

1. **Scope and identity.** Tenant, account/book, legal risk domain, mandate ID/version/signature, permitted agent, instrument, currency/quantity scale, trusted mark source and freshness, and sender/receiver IDs are explicit. Repeating a scoped idempotency key cannot create a second execution; changed economics under the same key cannot overwrite the first. Support two child agents in a shared domain; an unrelated domain never lends capacity.
2. **A coherent admission cut.** Fixed-point amounts and explicit rounding. With fixed mark and long-only limits, high = confirmed quantity + all buys' open *committed* remainders; do not net an unfilled sell. For a short-capable book also track the low bound from all open sells. Derive gross, daily turnover, simultaneous cash and position caps separately: releasing a canceled remainder is not a refund of money already spent or a reset of daily filled turnover. Bind authority and mark/version evidence to the serialized reservation; recheck authority at dispatch against its allowed scope. Changed epoch/incomplete source must never silently grant new authority. If exposure is already over cap, forbid risk increases; separately measure explicitly signed risk-reducing actions and the risk of false refusal. A kill or revocation does not erase a fill or authorize liquidation.
3. **Separate the axes.** Record review status, commitment status, transport status and actual cumulative effect independently. A local unsent rejection can void a local unsubmitted reservation only if non-dispatch is established. Submitted, missing ACK, acknowledged, partial, and cancel-requested keep the still-possible remainder charged, including when process/client times out. No dispatch on a mere recommendation. Never report “complete” from an intent. Do not invent a final state when venue data are incomplete.
4. **Receipt contract.** Preserve source/event ID, economic execution ID, canonical order/aliases, bound account/instrument, cumulative filled, remaining, terminal reason, event/observed times, and local commit sequence. Merge only valid evidence within the right scope. Replay/duplicate has one economic effect. Missing receipts trigger a query/reconciliation rather than blind resubmission. Reconcile terminal-only status with economic fills; later bust/correction is an explicit linked event and reopens affected facts, not an in-place historical edit. For proven non-arrival require scoped history coverage over the send cut (including terminal orders) or an order-specific terminal attestation; pagination, stale/open-only snapshots and silence cannot supply that proof.
5. **Journal every attempt**, including denied, unknown and unchanged retries, with pre/post committed bounds, signed cap and mark cut, known outcome, evidence/reference, decision reason. An independent oracle scores attempted approvals and held legitimate work, not just fills. Keep normal-permit, exact-cap, reduce-only and recovery controls beside negative cases.

## Two candidate designs

**A. One serialized per-domain commit + append-only paper outcome tape (preferred reference).** Reserve and record a stable dispatch intent under one local transaction. An asynchronous paper double returns independently generated lifecycle records. Record them in an inbox once, then fold proven changes into positions, commitments and immutable “known at” history. Pin which state is authoritative and what a source is allowed to assert. Advantages: replayable, easy to audit and to falsify against an independent tape. Risks: contention on hot domains, pending reservations during unknowns, failover/decision-latency tails. Measure these; don't claim exactly-once delivery.

**B. Partitioned escrow with leased rights by book/agent + reconciliation.** Avoid a hot writer on independent domains. The existing Python hierarchy suggests a starting point, not proof across processes. Rights allocation, unused/reclaimed rights, sender failover and epoch change now have to be fenced; opposing legs, shared limits across instruments/venues and capital fragmentation can create false holds. Keep the same tape/oracle and controls as A. Consider B only when a reproducible workload shows A misses the agreed throughput/latency target and B can pass all A correctness/liveness gates. Neither design calls a broker here.

### Smallest observable contract; who can start now

- Start an independently owned fixture and scorer: one account, second isolated-account control, one fixed mark and signed cap, two or more hypothetical agents; record every attempt, reservation, receipt and cut. Use strict integer quantities and money; deterministic expected truth must not call the candidate’s admission, gate, or projection functions. The suite owner has a separate 700-unit opening / 1,000-unit cap case. Ours is an openly described development smoke probe, not a second independent validation of theirs.
- Shadow an existing candidate against the independent fixture, without external writes. Introduce one boundary at a time: reserve race; partial + unknown; cancel-pending; duplicate terminal; out-of-order or conflicted receipt; crash between reserve/send/receipt; revoked authority vs commit. Add a positive paired control for every negative family. When wrong, save the smallest failing branch, fix only the isolated candidate, and re-run the frozen suite. No blanket certification from one test.
- **Before W1:** freeze event shapes and authority/cut meanings, derive an independent golden paper tape, specify signed synthetic scopes and separate replay scoring; read and test isolated candidate behavior. No shared product-path edit or new provider needed.
- **After W1 evidence gates:** integrate only against the W1 authenticated scope/observation-cut API and receipt references. Require reproducible same-cut historical state after restart, scope isolation, no pending-as-done reporting, simulated atomic epoch-change/commit and fault/race coverage. No real adapter, credential, external order or deployment is implied. Post-integration broaden to multiple markets/currencies and load; each needs its own valuation, settlement and evidence contract.
- **Release evidence:** publish unsafe-admission count/attempts; false holds or denials/eligible controls; duplicate economic effects/duplicate inputs; unknown volume and age; release delay for resolved cases vs unresolved exposure; ledger replay mismatches/cuts; latency quantiles with test environment and traffic. Report timeouts and unsampled states. Missing measured targets or rare-state samples stay open, not a pass.

**Current state:** two local discovery rounds done; existing Python path passed one 14-event sequence. Native parity, independent full-lifecycle adjudication, integration and scale remain open. No founder decision required for the next internal synthetic check.

## Independent cross-check against the test lead's frozen tape

[Paper oracle and scope](01_TEST_GATE.md). After the oracle author froze the 700-unit case, the lead ran the real existing Python controller against its scenario in a second, initially empty temp directory. **The controller did not import the oracle.** Used a local synthetic signed fixture, no covariance/model or network; initial position seeded using an authoritative synthetic position snapshot. All four thread call intervals overlapped (a barrier after recording start and before admission); three ALLOW and one REFUSE; the fourth would have reached $106,000. Only one process, one interleaving; this is not a durable linearizability proof.

| Observed product behavior (100 USD fixed mark) | Finding |
| --- | --- |
| After burst: 700 held + 270 pending = 970 units. Partial of 40: 740 + 230 = 970; identical partial preserved exposure. | Matches reference. |
| Order 2 uncertain, new 90-unit request refused. Paper authority reports order 2 cancelled with zero filled; 740 + 140 = 880. Duplicate final left it unchanged. | Matches capacity requirements. Cancel-*requested* was not independently transmitted: candidate lacks that separate state. |
| The **exact same previously refused request object**, same idempotency key, was admitted after room freed. | **Mismatch** with the candidate outward contract: independent oracle specified replay of refusal until a fresh request. Native product behavior not tested. The Python controller remembers allowed keys, not every denied attempt. This is not by itself an over-cap acceptance. |
| Continuing from that newly admitted 90-unit reservation, terminal order 1 reports 52 cumulative fills; 12 previously unseen units are booked, 38 unfilled units released: 752 + 180 = 932. Next +68 approved exactly at 1,000; +1 refused. | Matches capacity and late-fill arithmetic. This tail uses the observed retry, not the reference’s fresh O6 ID, and therefore does not erase the identity mismatch. |

**Reversible paper default:** use separate, typed states: (1) `awaiting_review_unreserved` can never dispatch and has no claim on capacity; its approval initiates a *new*, explicitly linked decision, exercising current signed authority and capacity; (2) `reserved_awaiting_release` locks its allocation and cannot be counted as available until explicitly and validly resolved. Persist the result for each request identity, including refusals/holds. Identical retries return a receipt only (no new usable capability); any deliberate re-evaluation after circumstances change uses a new ID linked to the old one. Changed payload is a conflict, not a new attempt. Keep the older recorded reason visible and distinguish a fresh attempt from merely looking up an outcome. No change to production paths or owner permissions. Build this narrowly and then independently compare, rather than changing engines across the product.

### Reproducible concurrent diagnostic (safe synthetic, read-only imports)

Use the same environment described above (initially empty local scratch directory, the Bud venv, bytecode off, only the fork Python and tests/autonomy paths). The final expected value **exposes current mismatch**; when a future candidate fixes durable refusals, adapt the diagnostic to compare against the frozen reference and use a fresh ID for the tail. Do not use the legacy acceptance of a replay as a desired permanent test assertion.

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from time import monotonic_ns
from autonomy_helpers import make_controller, make_contract, req
from orderguard_autonomy.admission import SupervisionConfig
from orderguard_autonomy.state import L, project_bounds

actors = tuple(f"a{i}" for i in range(1, 9))
sym = "NVDA"
cfg = {"autonomy.review_above_usd": 20_000., "portfolio.max_issuer_weight": 1.,
       "portfolio.max_sector_weight": 1., "portfolio.max_scenario_loss_usd": 90_000.}
ctl = make_controller(make_contract(agents=actors, **cfg), model=False,
                      supervision=SupervisionConfig(drift=False, herding=False, pacing=False, loops=False))
ctl.reconcile([], {sym:700}, complete=True)
inputs = [req(ctl,a,sym,"buy",90,key="R"+a) for a in actors[:4]]
barrier = Barrier(4)
def api(r):
    start=monotonic_ns(); barrier.wait(timeout=5)
    result=ctl.admit(r)
    return result, start, monotonic_ns()
with ThreadPoolExecutor(4) as pool:
    rows=list(pool.map(api,inputs))
assert max(t for _,t,_ in rows) < min(u for _,_,u in rows)
def view():
    s=ctl.ledger.state
    q=s.positions.get(sym,0); hi=project_bounds(s,sym)[1]
    return q, hi-q, hi
winners=sorted([r.order_id for r,_,_ in rows if r.decision.value=="allow"],
               key=lambda oid:int(oid.split("-")[-1]))
assert len(winners)==3 and sum(r.decision.value=="refuse" for r,_,_ in rows)==1
assert view()==(700,270,970)
o1,o2,o3=winners
obs={o:dict(order_id=o,status="accepted",filled=0) for o in winners}
for o in winners: ctl.on_status(o,L.SUBMITTED)
def observe(o,st,q):
    obs[o]=dict(order_id=o,status=st,filled=q)
    ctl.reconcile(list(obs.values()),None,complete=True)
for _ in range(2):
    observe(o1,"partially_filled",40); assert view()==(740,230,970)
ctl.on_status(o2,L.UNCERTAIN)
before=req(ctl,actors[4],sym,"buy",90,key="unknown-attempt")
assert ctl.admit(before).decision.value=="refuse"
for _ in range(2):
    observe(o2,"canceled",0); assert view()==(740,140,880)
again=ctl.admit(before).decision.value
print("same request after previous refusal:", again, "(desired: historical refusal, no new commitment)")
if again=="allow":
    observe(o1,"canceled",52); assert view()==(752,180,932)
    assert ctl.admit(req(ctl,actors[6],sym,"buy",68,key="edge")).decision.value=="allow"
    assert ctl.admit(req(ctl,actors[7],sym,"buy",1,key="over")).decision.value=="refuse"
    assert view()==(752,248,1000)
```

**Next owned work:** retain per-attempt evidence and paper-resolve the identity mismatch before making an adapter claim. Then test restart, scope and policy races independently; the two working spot checks cannot substitute for those. No request for founder intervention.
