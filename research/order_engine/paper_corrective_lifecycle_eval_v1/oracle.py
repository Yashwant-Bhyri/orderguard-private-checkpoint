"""External acceptance oracle. Reads receipts only; cannot produce revisions or write a fill/funds ledger."""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path
PIN="bcd2556246cce3b3fa290b3761449ff807978a157cfa0a5eb8155f99665540f7"
def n(v):return type(v) is int and v>=0
def pin(v):return isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v) is not None
def st(x,reason):return {'status':x,'reason':reason}
def judge(r):
    keys=('source_and_subject','linked_before_after','historical_and_duplicate','residual','independent_order','untrusted_effects')
    out={k:st('not_measured','no_enrolled_observation') for k in keys}
    if not isinstance(r,dict):return out
    s=r.get('source')
    if not (isinstance(s,dict) and s.get('role')=='existing_authoritative_paper_execution_writer'
        and all(pin(s.get(k)) for k in ('enrollment_pin','account_generation','logical_order','physical_order','occurrence'))
        and s.get('supports_linked_revisions') is True):
        out['source_and_subject']=st('unsupported','no_enrolled_execution_revision_authority');return out
    out['source_and_subject']=st('pass','relative_to_externally_enrolled_paper_authority')
    b,l=r.get('before'),r.get('after')
    if not all(isinstance(x,dict) and pin(x.get('source_cut_sha256')) and n(x.get('knowledge_sequence'))
               and all(x.get(k)==s[k] for k in ('account_generation','logical_order','physical_order','occurrence')) for x in (b,l)):
        return out
    if not (pin(b.get('revision')) and pin(l.get('revision')) and l.get('replaces_revision')==b['revision']
        and l['revision']!=b['revision'] and b['source_cut_sha256']!=l['source_cut_sha256']
        and l['knowledge_sequence']>b['knowledge_sequence'] and l.get('quantity_convention')=='replacement'
        and l.get('unit')==b.get('unit') and isinstance(l.get('unit'),str) and l['unit']
        and b.get('complete_execution_roster') is True and l.get('complete_execution_roster') is True
        and pin(b.get('unchanged_other_execution_roster')) and b['unchanged_other_execution_roster']==l.get('unchanged_other_execution_roster')
        and all(n(x.get(k)) for x in (b,l) for k in ('target_units','executed_total'))):
        out['linked_before_after']=st('not_measured','missing_or_incompatible_link_or_unit');return out
    expected=b['executed_total']-b['target_units']+l['target_units']
    def check(condition):return st('pass' if condition else 'fail','compared_with_independent_expectation')
    out['linked_before_after']=check(b['target_units']<=b['executed_total'] and expected==l['executed_total'])
    if all(k in l for k in ('later_read_of_old_cut_sha256','duplicate_read_executed_total','duplicate_same_revision')):
        out['historical_and_duplicate']=check(l['later_read_of_old_cut_sha256']==b['source_cut_sha256']
             and l['duplicate_same_revision'] is True and type(l['duplicate_read_executed_total']) is int
             and l['duplicate_read_executed_total']==expected)
    if set(('arithmetic_remainder','unclassified_units','reported_working','working_source')) <= set(l) and n(l.get('accepted_units')):
        arithmetic=l['accepted_units']-expected
        if l.get('complete_disposition_roster') is True and n(l.get('confirmed_cancelled_units')) and n(l.get('confirmed_working_units')):
            residual=arithmetic-l['confirmed_cancelled_units']-l['confirmed_working_units']
            ok=residual>=0 and type(l['unclassified_units']) is int and l['unclassified_units']==residual
        else:ok=l['unclassified_units'] is None
        out['residual']=check(ok and arithmetic>=0 and type(l['arithmetic_remainder']) is int and l['arithmetic_remainder']==arithmetic
             and (l['reported_working'] is None if not pin(l['working_source'])
                  else n(l['reported_working']) and l['reported_working']==l.get('confirmed_working_units')))
    q=r.get('other_order')
    if isinstance(q,dict) and pin(q.get('physical_order')) and q['physical_order']!=s['physical_order'] and q.get('spans_same_correction') is True and all(pin(q.get(k)) for k in ('before_state','after_state')):
        out['independent_order']=check(q['before_state']==q['after_state'])
    u=r.get('untrusted_control')
    if isinstance(u,dict) and u.get('presented_to_actual_admission') is True and all(pin(u.get(k)) for k in ('before_execution','after_execution','before_funds','after_funds')):
        out['untrusted_effects']=check(u.get('admitted') is False and u['before_execution']==u['after_execution'] and u['before_funds']==u['after_funds'])
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('receipt',type=Path,nargs='?');p.add_argument('--enrolled-sha256');a=p.parse_args()
    if hashlib.sha256(Path(__file__).with_name('EXPECTATIONS.md').read_bytes()).hexdigest()!=PIN:p.error('frozen expectations changed')
    if bool(a.receipt)!=bool(a.enrolled_sha256):p.error('supply receipt and independently enrolled digest together')
    obj=None
    if a.receipt:
        raw=a.receipt.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.enrolled_sha256:p.error('receipt digest mismatch')
        obj=json.loads(raw)
    out=judge(obj)
    print(json.dumps({'expectations_sha256':PIN,'receipt_sha256':a.enrolled_sha256,'checks':out},indent=2,sort_keys=True))
    statuses={v['status'] for v in out.values()}
    raise SystemExit(1 if 'fail' in statuses else 0 if statuses=={'pass'} else 2)
