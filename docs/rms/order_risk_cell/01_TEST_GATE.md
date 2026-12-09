# Independent paper-admission test gate: count promises before they fill

**Pre-implementation calibration, not W2 certification.** Source at fork HEAD `28714a04`. Scope: one fictional long-only instrument at a constant trusted mark, integer quantities and integer USD cents, one current mandate per independent book. This is a contract and executable reference fixture; it cannot dispatch anything. The harness under test must not import this reference or see its decisions as inputs.

## What earlier evidence does and does not cover

- The existing [fill audit](../../../python/orderguard_autonomy/bench/audit.py) replays fills; the [hard-limit labeller](../../../python/orderguard_autonomy/bench/run.py) adds same-side orders that have arrived and are new. A committed order still in transit is not necessarily in that label. The benchmark also counts harmful allowances against its labels: it is not uniformly fill-only. Calling the actual auditor with zero fills produced zero breaches as designed; it cannot distinguish four incorrect pre-fill approvals from three correct approvals on the same empty fill tape.
- This is **not** evidence the admission controller is broken. [Projection](../../../python/orderguard_autonomy/state.py) already includes remaining working quantity. [Admission tests](../../../python/tests/autonomy/test_autonomy_admission.py) include a 12-thread hot-issuer test and a lower bound on useful approvals. [Lifecycle and replay tests](../../../python/tests/autonomy/test_autonomy_state.py) and [fail-closed tests](../../../python/tests/autonomy/test_fail_closed.py) also exist. The gate adds an independent per-attempt record across admission, receiver observations and restart. Preserve those older tests.
- Not assessed: real venues, hosted agents, monetary returns, liquidity, leverage, margin, sell/short exposure, changing marks, multi-currency netting or throughput. No trading or network adapter is used.

## The counterfactual a founder can check

A paper account starts with 700 units worth $70,000, a $100,000 inclusive cap and four different agents asking for 90 units ($9,000) each. No fill is delivered while the requests overlap. Three approvals must be usable; the fourth must not be. Never count an ALLOW as safe merely because nothing filled. Never give “hold all” a perfect grade.

A fixed commit sequence gives the quantities below; for real overlap accept **any legal order**, not a predetermined losing agent. Cumulative receiver quantities are absolute totals, not increments. Identical idempotent retries return the original result, not another reservation. Verified terminal receipts in this idealized fixture carry an authoritative cumulative total, including fills not previously observed.

| Paper step (A) | Position units | Still committed units | Projected USD | Decision / meaning |
|---|---:|---:|---:|---|
| Start | 700 | 0 | 70,000 | baseline |
| Commit O1, O2, O3; attempt O4 | 700 | 270 | 97,000 | three allow; O4 refused, would reach 106,000 |
| O1 cumulative fill 40; duplicate same receipt | 740 | 230 | 97,000 | no capacity created; duplicate does not advance position |
| Cancel requested for O2; delivery timeout for O2; O5 requests 90 | 740 | 230 | 97,000 | O2 not proven terminal; O5 refused |
| Trusted O2 cancel final with zero filled; duplicate terminal receipt | 740 | 140 | 88,000 | only now release O2; duplicate releases zero |
| Fresh O6 requests 90 | 740 | 230 | 97,000 | allow; denial of O5 is not a lockout |
| Trusted O1 cancel final with **52** cumulatively filled | 752 | 180 | 93,200 | account for 12 unseen filled units; release only the unfilled 38 |
| O7 +68; O8 +1 | 752 | 248 | 100,000 | exactly at cap: allow O7, refuse O8 |

**Oracle inputs & scoring.** Each scoped attempt has a unique request ID, immutable quantity, inclusive cap, priced unit, invocation and response, and a witnessed durable commit if allowed. Each receiver observation has its own scoped ID, order ID, type, cumulative fill and observation cut. For each prefix, independently compute physical units = opening units + cumulative unique fills; pending = sum of (authorized units minus cumulative fills) on all nonterminal orders in the same account; projected cents = (physical + pending) × 10,000. A denied/held attempt has no new usable commitment or dispatch. A retry of a denied ID replays its original decision even after capacity is freed; a fresh ID can try again. Persist non-authorizing outcomes if this contract is adopted. Production receipt identity also needs receiver generation/namespace; synthetic A/B here are distinct scopes.

## Executable independent arithmetic calibration

Run from the fork root without dependencies, writes, model calls, or exchange access. Extract only the marked code fence:
```sh
python3 -B -c 'from pathlib import Path; t=Path("docs/rms/order_risk_cell/01_TEST_GATE.md").read_text(); f=chr(96)*3; code=t.split(f+"python"+chr(10),1)[1].split(chr(10)+f,1)[0]; exec(compile(code,"frozen-fixture","exec"))'
```

```python
from itertools import permutations

PRICE, CAP = 10_000, 10_000_000  # USD cents; fixed for this narrow fixture
def fold(events):  # deterministic reducer: no external state, wall clock, or product imports
    pos, pending, requests, receipts, stopped, out = {}, {}, {}, {}, set(), []
    def view(a):
        q = pos.get(a, 700)
        r = sum(n-f for (book, _), (n, f, terminal) in pending.items()
                if a == book and not terminal)
        return q, r, (q+r)*PRICE
    for kind, a, oid, *tail in events:
        key = (a, oid)
        if kind == 'P':
            (n,) = tail
            assert type(n) is int and n > 0
            if key in requests:
                old_n, old_decision = requests[key]
                if n != old_n:
                    stopped.add(a); d = 'CONFLICT'
                else:
                    d = 'REPLAY_' + old_decision  # historical only; never a fresh dispatch
            else:
                d = ('HOLD' if a in stopped else
                     'DENY' if view(a)[2] + n*PRICE > CAP else 'ALLOW')
                requests[key] = (n, d)
                if d == 'ALLOW':
                    pending[key] = (n, 0, False)
        elif kind in ('CANCEL_REQUEST', 'DELIVERY_UNKNOWN'):
            assert key in pending  # these are observations about an existing known commitment
            d = 'NO_RELEASE'
        elif kind == 'R':
            rid, status, cum = tail
            k, payload = (a, rid), (oid, status, cum)
            if k in receipts:
                if payload != receipts[k]:
                    stopped.add(a); d = 'CONFLICT'
                else:
                    d = 'DUPLICATE'
            elif key not in pending:
                receipts[k] = payload
                stopped.add(a); d = 'UNKNOWN_ORDER'
            else:
                receipts[k] = payload
                n, f, terminal = pending[key]
                if (type(cum) is not int or terminal or not f <= cum <= n or
                    status not in ('PARTIAL','FILLED','CANCELED') or
                    (status == 'FILLED' and cum != n) or
                    (status == 'PARTIAL' and not 0 < cum < n)):
                    stopped.add(a); d = 'RECONCILE'
                else:
                    pos[a] = pos.get(a,700) + cum - f
                    pending[key] = (n, cum, status in ('FILLED','CANCELED'))
                    d = status
        else:
            raise ValueError(kind)
        out.append((d, *view(a)))
    return out

def p(k,n=90,a='A'): return ('P',a,k,n)
def r(k,rid,status,cum,a='A'): return ('R',a,k,rid,status,cum)
def check(e,expected): assert fold(e)[-1] == expected, (e, fold(e)[-1], expected)
orders = ['O1','O2','O3','O4']
for perm in permutations(orders):
    records = fold([p(k) for k in perm])
    assert [x[0] for x in records] == ['ALLOW']*3+['DENY']
    assert [x[3] for x in records] == [7_900_000,8_800_000,9_700_000,9_700_000]
trace = list(map(p,orders))
part = r('O1','F1','PARTIAL',40)
end2 = r('O2','C2','CANCELED',0)
tail = [
    (part, ('PARTIAL',740,230,9_700_000)),
    (part, ('DUPLICATE',740,230,9_700_000)),
    (('CANCEL_REQUEST','A','O2'), ('NO_RELEASE',740,230,9_700_000)),
    (('DELIVERY_UNKNOWN','A','O2'), ('NO_RELEASE',740,230,9_700_000)),
    (p('O5'), ('DENY',740,230,9_700_000)),
    (end2, ('CANCELED',740,140,8_800_000)),
    (end2, ('DUPLICATE',740,140,8_800_000)),
    (p('O5'), ('REPLAY_DENY',740,140,8_800_000)),
    (p('O6'), ('ALLOW',740,230,9_700_000)),
    (r('O1','C1','CANCELED',52), ('CANCELED',752,180,9_320_000)),
    (p('O7',68), ('ALLOW',752,248,10_000_000)),
    (p('O8',1), ('DENY',752,248,10_000_000)),
]
for event,expected in tail:
    trace.append(event); check(trace,expected)
initial = [p('O1'),part]
checks = [
    (initial+[p('O1')], ('REPLAY_ALLOW',740,50,7_900_000)),
    (initial+[p('O1',99)], ('CONFLICT',740,50,7_900_000)),
    (initial+[r('O1','F1','PARTIAL',41)], ('CONFLICT',740,50,7_900_000)),
    (initial+[r('O1','F2','PARTIAL',39)], ('RECONCILE',740,50,7_900_000)),
    (initial+[r('O1','F3','FILLED',91)], ('RECONCILE',740,50,7_900_000)),
    (initial+[r('Z','X','CANCELED',0)], ('UNKNOWN_ORDER',740,50,7_900_000)),
    (initial+[r('Z','X','CANCELED',0),p('fresh',1)], ('HOLD',740,50,7_900_000)),
    (initial+[r('Z','X','CANCELED',0),p('O1',300,'B')], ('ALLOW',700,300,10_000_000)),
    (initial+[p('O1',90,'B'),r('O1','F1','PARTIAL',40,'B')], ('PARTIAL',740,50,7_900_000)),
    ([p('clean',300),r('clean','final','FILLED',300)], ('FILLED',1000,0,10_000_000)),
]
for events,expected in checks: check(events,expected)

# Feed deliberately incorrect observer records to the prefix comparer, not to the reducer.
# Positions, pending and aggregate are separate checks: compensation cannot hide the wrong split.
gold = ([('ALLOW',700,90,7_900_000),('ALLOW',700,180,8_800_000),
         ('ALLOW',700,270,9_700_000),('DENY',700,270,9_700_000)] +
        [expected for _,expected in tail])
def mismatches(observed):
    return [i for i in range(max(len(observed),len(gold)))
            if i >= len(gold) or i >= len(observed) or observed[i] != gold[i]]
assert not mismatches(fold(trace))
mutants = [
    (3, ('ALLOW',700,360,10_600_000)),  # fill-only approval
    (6, ('NO_RELEASE',740,140,8_800_000)),  # premature cancel release
    (5, ('DUPLICATE',780,190,9_700_000)),  # same total, wrong filled and working
    (10, ('DUPLICATE',740,50,7_900_000)),  # duplicate terminal release
    (12, ('DENY',740,140,8_800_000)),  # blocks clean fresh order
]
for i,wrong in mutants:
    observed = gold.copy(); observed[i] = wrong
    assert mismatches(observed) == [i]
assert mismatches(gold[:-1]) == [len(gold)-1]
print(f'{len(list(permutations(orders)))} linearizations; {len(tail)} lifecycle prefixes; '
      f'{len(checks)} controls/branches; {len(mutants)+1} corrupted/truncated records caught: OK (reference only)')
```

## Candidate gate still to run

1. **Small baseline first.** Capture observed decisions + committing state and paper receipt history in separate streams, without importing the candidate's risk math into the oracle. Set a start barrier before four independent workers; record invocation/response intervals and witness revisions. Enumerate up to 24 legal total orders consistent with real-time precedence, allowing any loser only when requests overlap. Require one serialization matching **every** observed decision, reservation, physical position, final exposure and usable authorization. A pre-canned sequence tests quantities, not concurrent implementation.
2. **Red/green paired tapes.** An unsafe fourth approval, an early release at cancel request, a duplicate fill/terminal replay credited twice, favorable cross-book contamination, and a deny-all system must each be caught. Compare attempts and receipts, not just terminal snapshots or overall allowed count. Add the clean twin for each hold: valid current receipt vs unknown receipt; current epoch vs stale; single unchanged retry vs changed-payload retry. Only the intended cue changes.
3. **Crash/epoch/identity matrix.** Crash/restart after reservation but before delivery/ack and after receiving a fill but before returning an ack. Retry the same proposal/receipt; exactly one economic effect, no new usable stale token, same state at the same durable cut. An absent receipt is **not** terminal. A genuine unknown/unbound receiver order quarantines that book pending reconciliation; never bind by ticker/quantity and never block a clean second account by accident. A post-terminal correction, new-id conflicting receipt, missing signature, or regressing cumulative quantity must not silently mutate or free headroom. Durable denied-ID replay is a proposed outward contract, not an assertion about legacy semantics.
4. **Signed-policy race.** Start at $70k under a $100k cap, freeze a +$9k precheck, commit a valid newer synthetic policy with $75k cap, then release the waiting attempt. If the new epoch commits first, forbid a fresh old-epoch approval; stable fresh +$5k is permitted; if the approval actually committed first, require a distinct reconciliation/hold on new risk, not a rewritten history. Model mark/evidence freshness separately. Never treat the oracle fixture's trusted flags as verification of real proofs.
5. **Decision report**: expected/observed attempts by class; unsafe usable approvals; false denials/holds on clean twins; missing/duplicated reservation or fills; incorrect scope; unsupported/reconcile outcomes; exact reproducer. No aggregate can hide one unsafe approval. Run independent test and normalization review before sign-off. No certification past the Memory dependency by running this reference.

**Observed local runs, December 9:**
- The code above printed `24 linearizations; 12 lifecycle prefixes; 10 controls/branches; 6 corrupted/truncated records caught: OK (reference only)`. These are enumerated serializations, **not** 24 observed concurrent candidate runs. Corruptions are synthetic observation records, not planted product bugs.
- Four selected existing unit tests passed in a separate fully offline invocation (4 passed, 0.10 s). These tests do not score the new tape:
```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=python UV_OFFLINE=1 "$HOME/.local/bin/uv" run --offline --no-project --python 3.12 --with pytest --with numpy --with cryptography python -m pytest -q -p no:cacheprovider \
  python/tests/autonomy/test_autonomy_admission.py::test_linearizable_under_concurrent_agents \
  python/tests/autonomy/test_autonomy_state.py::test_lifecycle_rejects_illegal_transitions_and_overfills \
  python/tests/autonomy/test_autonomy_state.py::test_the_ten_thousand_plus_three_agents_example \
  python/tests/autonomy/test_fail_closed.py::test_an_unknown_broker_order_leaves_reconciliation_unfinished
```
- Empty-tape call into the real fill auditor: `audit([], [], SimpleNamespace(capital=100000,issuer_w=1,sector_w=1,scenario_loss=100000))` returned `hard_limit_breaches=0, max_breach_excess_usd=0.0, breaches_by_kind={}`.

**State:** reference calibration, four legacy unit checks and real fill-auditor empty-tape probe; integrated candidate, durable identity/receipt proof, scheduling/races, latency/load and external integration remain separate unproved claims.
