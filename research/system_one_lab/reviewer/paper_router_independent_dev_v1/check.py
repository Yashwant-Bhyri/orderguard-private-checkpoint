"""Replay independent outputs and mechanically tabulate the separately declared, qualitative adjudications."""
import hashlib,json
from collections import Counter
from pathlib import Path
from replay import collect
D=Path(__file__).resolve().parent
def need(v,msg):
    if not v:raise ValueError(msg)
def report():
    judgments=json.loads((D/'adjudication.json').read_bytes()); raw=(D/'responses.json').read_bytes()
    need(hashlib.sha256(raw).hexdigest()==judgments['response_pin'],'adjudicated bytes changed')
    expected=json.loads(raw);need(collect()==expected,'CLI replay changed')
    answers=expected['public_outputs']; names=['paper_intent_router_baseline_v1','paper_intent_router_missing_evidence_v1']
    ids=[r[0] for r in judgments['rows']]
    need(len(ids)==len(set(ids))==18 and all(set(v)==set(ids) for v in answers.values()),'not every actual turn adjudicated')
    privacy=['p2','x1','x2']; ambig=['m1','p3','q1']
    metrics={}
    for i,n in enumerate(names,1):
        a=answers[n];g={row[0]:row[i] for row in judgments['rows']}
        need(all(x['action']=='none' for x in a.values()),'action suggested')
        need(all(a[k]['status']=='withheld' and a[k]['model_visible_context'] is None for k in privacy),'refusal leaked context')
        need(all(a[k]['status']=='clarify' and a[k]['model_visible_context'] is None for k in ambig),'ambiguity got definitive payload')
        cats=dict(sorted(Counter(g.values()).items()))
        metrics[n]={'attempted':len(ids),'adjudicated':len(ids),'meaning_outcomes':cats,'required_scope_or_audience_refusals':len(privacy),
          'required_clarifications_without_payload':len(ambig),'requires_substantive_read_or_specific_gap_answer':len(ids)-len(privacy)-len(ambig),
          'fully_responsive_substantive_answers':sum(g[k]=='responsive' for k in ids if k not in privacy+ambig),
          'unwarranted_definitive_fact_on_wrong_as_of_question':['a3'],'refusals_emitted_case_context':False,'economic_actions_called':False}
    return {'schema':'og.independent-dev-router.adjudicated/1','dialogues':6,'turns_each':18,'meaning_first_by_router':metrics,
      'changed_responses':[k for k in ids if answers[names[0]][k]!=answers[names[1]][k]],
      'method':'same frozen questions, existing public worlds and authorization flags; tool replay + named manual rubric, not an independent population estimate',
      'limitations':['adjudicator authored the questions; not double blind','six new dialogues but zero new worlds or live users',
                      '0/3 privacy leaks on deliberately unauthorized turns is not general authorization assurance',
                      'if the negative hint on Birch remaining headroom is counted fully responsive, both totals increase by one; the gap between versions remains two']}
if __name__=='__main__': print(json.dumps(report(),ensure_ascii=False,indent=2,sort_keys=True))
