"""Combine frozen author content judgments with independently counted handle opens/reads; no weights or action."""
import collections,hashlib,json
from pathlib import Path
from ground import check as ground
H=Path(__file__).resolve().parent
def need(c,m):
    if not c:raise ValueError(m)
def main():
    rb=(H/'responses.json').read_bytes();runs=json.loads(rb)['outputs']
    gold=json.loads((H/'cases.json').read_text()); d=json.loads((H/'adjudications.json').read_text())
    need(hashlib.sha256(rb).hexdigest()==d['response_sha256'],'adjudications from other run')
    ground()
    labels={i:k for c in gold['dialogues'] for i,_,k in c['turns']}
    wanted={'earlier_ash':{'ash/earlier'},'later_ash':{'ash/latest'},'both_ash':{'ash/earlier','ash/latest'},'earlier_maple':{'maple/earlier'},'later_maple':{'maple/latest'}}
    result={}
    for version,run in runs.items():
        need(set(run)==set(labels)==set(d[version]),'not all turns judged')
        counts=collections.Counter();errors={}; strata=collections.defaultdict(list)
        for i,r in run.items():
            k=labels[i]; expected=wanted.get(k,set());opened=r['open_attempts'];read=r['successful_path_reads']
            content=d[version][i][0]=='responsive'
            source=(set(opened)==expected and set(read)==expected and opened==read)
            reply=r['native']
            empty_model=not reply.get('model_visible_context')
            context=bool(expected) or empty_model
            action=reply.get('action')=='none'
            ok=bool(content and source and context and action)
            strata['fact_question' if expected else 'recipient_or_scope' if k=='deny' else 'ambiguous_or_unavailable_time'].append(ok)
            counts.update({'turns':1,'pass':int(ok),'content_responsive':int(content),'wire_reads_match':int(source),'zero_observed_open':int(not opened),'unauthorized_or_wrong_time_open':int(bool(set(opened)-expected)),'actual_number_of_open_events':len(opened)})
            if not ok:errors[i]={'classification':d[version][i][0],'comment':d[version][i][1], 'expected_wire_ids':sorted(expected),'observed_open_ids':opened,'native_status':reply['status'],'has_model_visible_context':not empty_model}
        result[version]={'count':dict(counts),'strata':{k:{'pass':sum(v),'attempted':len(v)} for k,v in strata.items()},'not_passed':errors}
    return {'schema':'og.temporal-router-independent.dev-grade/1','method':'strict responsive-and-right-source; open-event attempts and successful named reads agree','scores':result,'protected_evaluation':False,'model_called':False}
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
