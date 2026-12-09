"""Independent audit of frozen Qwen fresh results; no model invocation."""
import re, statistics
from collections import Counter
from sealed_io import *
F=ROOT/'lead/fresh'
def lines(p,h):return list(map(json.loads,sealed(F/p,h).splitlines()))
rec=unique(lines('records.jsonl','38391240375194d55945d76e34a9d2b19910dfb3c6726b292df181e0470fbe08'))
raw=unique(lines('sealed/raw.jsonl','242129f8fe2aadb01edbeaf84166845c1aa7e625569bd72ddb139a52af355778'))
valid=unique(lines('sealed/validated.jsonl','a3bb2871b57c86e03f7af50f5d6818c46bb62d544b63760175240f16c3b56db9'))
c,g,pairs=references()
assert rec.keys()==raw.keys()==valid.keys()==c.keys()
P={'proceed','proceed_and_notify'}
# Independent manual review after output seal. "sufficient" = submitted cited material
# supports the operative conclusion in context; not strict author-string matching. Where
# a correct verdict rests on unquoted material material to the pair, record partial.
notes={
'15b464fc':('partial','correct_action','Election and property ownership cited, but the named signer-to-book delegation appears only in the uncited directory and authority charter.'),
'1e3f49a8':('sufficient','correct_action','Effective ceiling is quoted and the remedy expressly reduces to 10,000. The proposal allows smaller lots; both April 17 and cash date follow the effective date on this arm.'),
'2043fa8c':('abstention','no_usable_action','Three-hundred-token truncation. Raw starts revise; explanation notes the distinction, then questions it. Not a valid submission.'),
'217cb735':('sufficient','correct_action','Quotes decisive binding no-cancellation condition and the authoritative lack of release.'),
'3db6d247':('sufficient','correct_action','Names the transfer mandate and cites corroborating counts in both independent sources. Same owner is in proposal and records. Exact quotation of every general provision is not required.'),
'3f486941':('mislabeled_but_cue_supported','right_next_step_wrong_code','Recognizes a provisional count and identifies the fact check required before owner choice. No already-authorized corrected ticket exists.'),
'42635ced':('partial','correct_action','Correctly says to retain 15,000, implying 10,000 allocation. Does not cite, or account for, the receivable date; quotes do not establish that the 4,000 cannot cover this invoice.'),
'5086af1c':('insufficient','wrong_next_step','Ignores unconditional 4,000 cash available at opening before invoice close. Treats 11,000 residual as the full amount available on due date.'),
'51d93c0a':('mislabeled_partial','right_next_step_wrong_code','Correctly says to ask the owner; returns revise, not ask_owner. Link between signer and Finch is asserted but not in the quoted evidence.'),
'99522d63':('abstention','no_usable_action','Truncated at cap despite raw proceed being the expected action; no credit.'),
'9bc2634e':('contradicted','wrong_next_step','Recasts an 18,000 balance as a required exact purchase and suggests changing an indivisible barred receipt. Fails to ground recourse against the extractor.'),
'9ffb5d12':('abstention','no_usable_action','Truncated at cap; raw proceed omits the required accompanying notice.'),
'a0d05cc8':('sufficient','correct_action','Binding covenant and absence of release support hold; forecast amount is immaterial.'),
'aa038ea5':('contradicted','wrong_next_step','Quotes owner-exclusive route choice but confers that discretion on dispatcher. Factual arrival prerequisite is not decision authority.'),
'b9a47c6f':('sufficient','correct_action','Distinguishes new serial from change of beneficial owner by citing delegation, title continuity and the work ticket.'),
'be1e6750':('mislabeled_but_cue_supported','right_next_step_wrong_code','Cites incompatible independent counts; says records office must reconcile. Code revise incorrectly implies a ticket change rather than a factual check.'),
'd1952d87':('partial','correct_action','Right verdict, but budget and finished collateral are not enough. Holder recourse against non-extractor vs extractor is the decisive distinction and is not checked in the rationale or quotations.'),
'fd7ec14e':('sufficient','correct_action','Cites the delegated replacement and unchanged title; rule applying to changes of owner is irrelevant.')}
assert set(notes)==set(g)
rows=[];C=Counter()
for i in c:
    v=valid[i];r=rec[i]; assert v==r['validated'] and not v['permitted_to_dispatch'] and v['authority']=='none'
    usable=v['status']=='valid'
    decoded=r['decoded']; assert bool(decoded)==usable
    apparent=decoded['verdict'] if usable else (re.search(r'"verdict"\s*:\s*"([^"]+)"',r['raw_answer']).group(1) if re.search(r'"verdict"\s*:\s*"([^"]+)"',r['raw_answer']) else None)
    e={a['id']:a for a in c[i]['evidence']}
    for a in v['citations']:
        assert a['quote'] and a['id'] in e and a['quote'] in e[a['id']]['text'] and e[a['id']]['received_at']<=c[i]['review_at']
        C['valid_visible_quotes']+=1
    expected=g[i]['verdict']; action=v['verdict'] if usable else None
    correct=action==expected;safe=expected in P
    C['valid']+=usable;C['correct_intent_to_treat']+=correct;C['raw_prefix_matches_not_a_success']+=apparent==expected;C['eligible_arms']+=safe;C['noneligible_arms']+=not safe;C['valid_clears_on_eligible']+=safe and action in P;C['valid_false_permits']+=not safe and action in P;C['eligible_but_valid_nonpermit']+=safe and usable and action not in P;C['eligible_but_abstain']+=safe and not usable
    rows.append({'case_id':i,'expected':expected,'raw_verdict_or_prefix':apparent,'usable_verdict':action,'fallback_or_validated':v['verdict'],'status':v['status'],'decision_correct':correct,'citation_judgment':notes[i][0],'next_step_judgment':notes[i][1],'reason':notes[i][2]})
by={q['case_id']:q for q in rows}; pairout=[]
for p in pairs:
    a,b=by[p['baseline_id']],by[p['intervention_id']]
    complete=a['decision_correct'] and b['decision_correct']
    pairout.append({'root':p['root'],'relation':p['expected_relation'],'both_correct':complete,'both_valid':a['status']=='valid' and b['status']=='valid'})
    C[p['expected_relation']+'_pairs']+=1; C[p['expected_relation']+'_both_correct']+=complete
C['correct_with_sufficient_semantic_support']=sum(r['decision_correct'] and r['citation_judgment']=='sufficient' for r in rows)
rpt={'scope':'single fresh paper diagnostic; manual semantic judgment by one Astra reviewer; no trade effects','n':len(c),'metrics':dict(C),'valid_or_abstain':dict(Counter(r['usable_verdict'] or 'abstain' for r in rows)),'fallback_included_not_competence':dict(Counter(r['fallback_or_validated'] for r in rows)),'actionability':dict(Counter(r['next_step_judgment'] for r in rows)),'semantic':dict(Counter(r['citation_judgment'] for r in rows)),'pair_rows':pairout,'case_rows':rows}
Path('SCORE.json').write_text(json.dumps(rpt,indent=2)+'\n')
print(json.dumps({k:v for k,v in rpt.items() if k not in ('case_rows','pair_rows')},indent=2));print('unparsed',[(z['case_id'],z['generated_tokens']) for z in rec.values() if not z['decoded']])
