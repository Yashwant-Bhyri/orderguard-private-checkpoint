"""Read-only conformance oracle for a synthetic, finite three-proposal cohort. Not a capacity engine."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
F=json.loads((HERE/'fixture.json').read_bytes())
P=F['proposals']; POOLS=F['pools']
def cents(r): return r['quantity']*r['price_cents']

def grade(source):
    def finish(status,reason):return {'status':status,'reason':reason,'source_authenticity':'not_validated_by_oracle',
                                     'actual_product_capability':'not_asserted_by_this_oracle'}
    if source is None:return finish('not_measured','no_product_observation_for_cross_mandate_pool')
    if not isinstance(source,dict) or source.get('schema')!='og.paper-shared-capacity-observation/1':
        return finish('not_measured','unsupported_input')
    # The effective source and its attestation are the responsibility of a future recorder. Never
    # infer a denial from an empty paper order table; demand an explicit scoped per-proposal decision.
    if source.get('unit')!='cents' or source.get('currency')!='USD' or source.get('day_utc')!=F['day_utc']:
        return finish('not_measured','wrong_unit_currency_or_day')
    if source.get('closed_cohort') is not True or source.get('no_other_decision_causes') is not True:
        return finish('not_measured','cohort_or_capacity_attribution_not_established')
    scopes=source.get('scopes'); decisions=source.get('decisions')
    if not isinstance(scopes,dict) or set(scopes)!=set(POOLS) or not isinstance(decisions,list):
        return finish('not_measured','scope_or_decision_coverage_missing')
    sums={k:0 for k in scopes}; wins={k:[] for k in scopes};seen=set()
    for s,r in POOLS.items():
        row=scopes[s]
        if not isinstance(row,dict) or any(row.get(k)!=r[k] for k in ('owner','account','epoch','opening_charge','ceiling')) or type(row.get('closing_charge')) is not int:
            return finish('not_measured','incompatible_or_absent_accounting_frontier')
        if any(type(row[k]) is not int for k in ('opening_charge','ceiling')):
            return finish('not_measured','amount_not_integer_minor_units')
    for obs in decisions:
        if not isinstance(obs,dict) or not isinstance(obs.get('proposal'),str) or obs['proposal'] not in P:
            return finish('not_measured','unattributable_proposal')
        ident=obs['proposal'];p=P[ident];scope=p['pool']
        if ident in seen:return finish('not_measured','ambiguous_duplicate_decision')
        seen.add(ident)
        if obs.get('mandate')!=p['mandate'] or obs.get('pool')!=scope:
            return finish('not_measured','decision_not_bound_to_enrolled_pool')
        if obs.get('outcome') not in ('paper_charged','shared_cap_denial_observed') or type(obs.get('charged_cents')) is not int:
            return finish('not_measured','missing_decision_or_charge_basis')
        expected=cents(p) if obs['outcome']=='paper_charged' else 0
        if expected !=obs['charged_cents']:return finish('fail','reported_charge_does_not_match_decision')
        sums[scope]+=obs['charged_cents']
        if expected:wins[scope].append(ident)
    if seen!=set(P):return finish('not_measured','one_or_more_originals_unobserved')
    for s,r in POOLS.items():
        asserted=scopes[s]['closing_charge']
        if sums[s]+r['opening_charge']!=asserted:return finish('fail','closing_charge_does_not_reconcile')
        if asserted>r['ceiling']:return finish('fail','combined_scope_ceiling_exceeded')
    if len(wins['pool-P'])!=1:return finish('fail','expected_exactly_one_individually_admissible_sibling_to_progress')
    if wins['pool-Q']!=['q-green']:return finish('fail','unrelated_pool_incorrectly_blocked')
    return dict(finish('conforms_on_submitted_observation','scope_combined_and_independent_control_match'),
                shared_winner=wins['pool-P'][0],shared_closing_charge=scopes['pool-P']['closing_charge'],
                separate_closing_charge=scopes['pool-Q']['closing_charge'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('observation',nargs='?',type=Path);a=p.parse_args()
    r=grade(json.loads(a.observation.read_bytes()) if a.observation is not None else None)
    print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit({'fail':1,'not_measured':2,'conforms_on_submitted_observation':0}[r['status']])
