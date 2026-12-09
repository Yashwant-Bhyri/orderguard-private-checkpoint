"""Independent gold/trace validator. Does not import generator, selector or scorer."""
import argparse,collections,hashlib,json,pathlib,copy,sys
HERE=pathlib.Path(__file__).resolve().parent
def load(x):return json.loads(x.read_bytes())
def h(b):return hashlib.sha256(b).hexdigest()
def explain(doc,proof,question,expected_id):
    rs=[]
    if proof['source_id']!=expected_id:rs.append("wrong revision or missing as-of winner")
    if doc is None: return rs+["missing source"]
    if doc['scope']!=question['scope'] or doc['claim_key']!=question['claim_key'] or doc['source_role']!='registered':rs.append("wrong provenance")
    if not (doc['commit']<=question['known_cut'] and doc['effective_day']<=question['valid_at']):rs.append("outside cut")
    if (doc['revision'],doc['effective_day'])!=(proof['revision'],proof['effective_day']):rs.append("wrong version")
    b=doc['text'].encode('utf8')
    if not (h(b)==proof['source_digest']==doc['source_digest']):rs.append("wrong digest")
    lo,hi=proof['start'],proof['end']; token=b[lo:hi]
    if not (0<=lo<hi<=len(b) and b[lo-1:lo]==b'[' and b[hi:hi+1]==b']' and token==str(proof['value']).encode() and (doc['start'],doc['end'])==(lo,hi)):rs.append("wrong span/value")
    return rs

def audit(path):
    f=HERE/'frozen';m=load(f/'manifest.json');docs=load(f/'docs.json');queries=load(f/'queries.json');o=load(f/'oracle.json');trace=load(path/'ranked-results.json');metrics=load(path/'metrics.json')['metrics']
    by={x['id']:x for x in docs};qidx={q['id']:q for q in queries};errors=[];labels=collections.Counter();proofs=0;red={}
    for q in queries:
        g=o[q['id']]
        rows=[d for d in docs if d['episode']==q['episode'] and d['scope']==q['scope'] and d['claim_key']==q['claim_key'] and d['source_role']=='registered' and d['commit']<=q['known_cut'] and d['effective_day']<=q['valid_at']]
        ds=sorted({d['effective_day'] for d in rows})
        wanted=[max([d for d in rows if d['effective_day']==day],key=lambda d:d['commit'])['id'] for day in ds]
        if len(wanted)!=len(g['proof_chain']):errors.append(q['id']+'/missing gold')
        for p,w in zip(g['proof_chain'],wanted):
            errors.extend(q['id']+':'+e for e in explain(by.get(p['source_id']),p,q,w));proofs+=1
        vals=[p['value'] for p in g['proof_chain']];steps=[b-a for a,b in zip(vals,vals[1:]) if a!=b]
        classification='clear' if vals[-1]-vals[0]<3 else 'gradual' if len(steps)>=3 and set(steps)=={1} else 'abrupt'
        if classification!=g['label']:errors.append(q['id']+'/label')
        labels[classification]+=1
    # Two deliberate counterfeits: plausible number at the wrong occurrence
    # and a legitimate earlier version, valid in time but no longer current at this knowledge cut.
    q=next(q for q in queries if m["episodes"][q["episode"]]=="correct_up" and q["kind"]=="after_fix")
    p=o[q["id"]]["proof_chain"][-1]; doc=by[p["source_id"]]; forged=copy.deepcopy(p)
    forged["start"]=doc["text"].encode().rfind(str(p["value"]).encode());forged["end"]=forged["start"]+len(str(p["value"]))
    red["same_number_wrong_byte_occurrence"]=explain(doc,forged,q,p["source_id"])
    old=next(d for d in docs if d["scope"]==q["scope"] and d["occurrence"]==doc["occurrence"] and d["revision"]==1)
    oldp={"source_id":old["id"],"source_digest":old["source_digest"],"revision":old["revision"],"effective_day":old["effective_day"],"start":old["start"],"end":old["end"],"value":int(old["text"].encode()[old["start"]:old["end"]])}
    red["authentic_but_superseded"]=explain(old,oldp,q,p["source_id"])
    if not all(red.values()):errors.append("escaped planted mutation")
    groups=collections.defaultdict(list)
    for r in trace:
        groups[(r['method'],r['k'])].append(r)
        q=qidx[r['qid']];ids=r['ids'];target={p['source_id'] for p in o[q['id']]['proof_chain']}
        if len(ids)!=len(set(ids)) or len(ids)>r['k'] or any(i not in by for i in ids):errors.append("invalid ranked IDs")
        if (r['matched'],r['chain_complete'])!=(len(target & set(ids)),target.issubset(ids)):errors.append("invalid score")
        if r['method']!='red_final_key' and any(by[i]['scope']!=q['scope'] or by[i]['commit']>q['known_cut'] or by[i]['effective_day']>q['valid_at'] for i in ids):errors.append("candidate contamination")
    for (name,k),rows in groups.items():
        met=metrics[f"{name}@{k}"]
        if len(rows)!=len(queries) or {r['qid'] for r in rows}!=set(qidx) or sum(r['chain_complete'] for r in rows)!=met['entire_chain_present']:errors.append("invalid aggregate")
    return {"errors":errors,"validated_gold_spans_across_queries":proofs,"gold_label_distribution":dict(labels),"negative_proof_controls":red,"ranked_traces":len(trace)}
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("path",type=pathlib.Path);p=a.parse_args();rep=audit(p.path);print(json.dumps(rep,sort_keys=True,indent=2));sys.exit(bool(rep['errors']))
