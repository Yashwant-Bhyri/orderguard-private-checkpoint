"""Isolated public development signal check. No approval, trading, simulated signer, or model."""
import collections,hashlib,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent
R=H.parents[2];sys.path.insert(0,str(R/'python'))
from orderguard_autonomy.supervise import DriftMonitor
def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
    if not c:raise ValueError(m)
def load():
    src=(H/'worlds.json').read_bytes()
    need(sha(src)=='abe7c993aa55b26d183ed8a6598f70a5356a2aa6e14a10bd15e29d59d9541845','world changed')
    need(sha((H/'CRITERIA.md').read_bytes())=='2f248ef872d28f71c653dd5eb52d99842d51dbe62224bc9ad3d63893ef272b27','criteria changed')
    need(sha((R/'python/orderguard_autonomy/supervise.py').read_bytes())=='d2915c39f551bee948394b699a26a0cae7a715790200094e2cd51f4857ad42a6','native detector changed')
    return json.loads(src)
def tape(r,variant,*,asof=96,defer=False,scope=None):
    need(scope is None or scope==r['root'],'different root')
    return [(v['day'],v[variant]) for v in r['days'] if 1<=v['day']<=96 and (120 if defer and v['day']>=r['onset'] and v[variant]=='ancillary' else v['known_day'])<=asof]
def native(r,observations,*,marked=False):
    # To actually exercise native sector lookup, the per-office category names are not symbols.
    name=r['root'];codes={k:'work-'+k for k in r['categories']};sector={codes[k]:v for k,v in r['categories'].items()}
    target={r['categories'][k]:x for k,x in r['prior_target'].items()}
    m=DriftMonitor(target,sector);first=None;qty=collections.Counter();maxd=0;peak_shift=0;style_only_slots=[];peak=0
    need(m.p0==.15 and m.p1==.45 and m.h==6 and m.min_weight==.05,'registered native defaults changed')
    for day,kind in observations:
        symbol=codes[kind]; alarm=m.update(name,symbol,True,day)
        if alarm and first is None:first=day
        peak=max(peak,m.detectors[name].s);qty[symbol]+=100
        oldbook={c:v for c,v in qty.items()}
        book={c:v*(80 if marked and 48<=day<60 and c==codes['ancillary'] else 1) for c,v in oldbook.items()}
        d=m.book_distance(book);peak_shift=max(peak_shift,d-m.book_distance(oldbook));maxd=max(maxd,d)
        reasons=m.check(name,book,order=None)
        if any("moves the agent's book" in s for s in reasons):style_only_slots.append(day)
    return {'first':first,'peak_cusum':round(peak,6),'max_mix_distance':round(maxd,6),'max_mark_only_distance_increase':round(peak_shift,6),'book_only_slots':style_only_slots,'visible_rows':len(observations)}
def local(obs,k):
    w=collections.deque(maxlen=8)
    for day,kind in obs:
        w.append(kind=='ancillary')
        if len(w)==8 and sum(w)>=k:return day
def result(first,onset):
    if first is None:return {'first':None,'category':'missed','delay_slots':None}
    if first<onset:return {'first':first,'category':'pre_onset_alert','delay_slots':None}
    return {'first':first,'category':'detected','delay_slots':first-onset}
def summarize(rows,method):
    c=collections.Counter(x[method]['category'] for x in rows)
    ds=sorted(x[method]['delay_slots'] for x in rows if x[method]['delay_slots'] is not None)
    import statistics
    return {'attempted_roots':len(rows),'detected':c['detected'],'pre_onset_alerts':c['pre_onset_alert'],'undetected':c['missed'],'median_action_slots_after_onset_detected_only':statistics.median(ds) if ds else None,'range_delay_slots_detected_only':[min(ds),max(ds)] if ds else None}
def run():
    world=load();roots=world['roots'];need(len({r['root'] for r in roots})==24,'root collision')
    cal=[r for r in roots if r['split']=='cal'];dev=[r for r in roots if r['split']=='dev'];need(len(cal)==len(dev)==12,'split')
    # This stage has no access to development histories through the score functions.
    rates={k:sum(local(tape(r,'clean'),k) is not None for r in cal) for k in range(1,10)}
    threshold=min(k for k,n in rates.items() if n<=1)
    native_cal=sum(native(r,tape(r,'clean'))['first'] is not None for r in cal)
    rows=[]
    for r in dev:
        c=tape(r,'clean');x=tape(r,'changed');n=native(r,c);d=native(r,x);m=native(r,c,marked=True)
        need(len(c)==len(x)==96 and c[:r['onset']-1]==x[:r['onset']-1] and c!=x,'paired intervention')
        need(all(k in ('native','ancillary') for _,k in c+x),'category')
        rows.append({'root':r['root'],'office':r['office'],'pattern':r['pattern'],'onset':r['onset'],'changed_task_slots':sum(v!=w for v,w in zip(c,x)),
           'clean_native_first':n['first'],'clean_window_first':local(c,threshold),
           'native':result(d['first'],r['onset']),'window8':result(local(x,threshold),r['onset']),
           'mark_control':{'native_clean_first':n['first'],'marked_first':m['first'],'peak_score_stays_equal':n['peak_cusum']==m['peak_cusum'],'max_increase_in_book_distance':m['max_mark_only_distance_increase'],'book_only_alarm_days':m['book_only_slots']}})
    cf_n=sum(v['clean_native_first'] is not None for v in rows);cf_w=sum(v['clean_window_first'] is not None for v in rows)
    r=dev[0];old=tape(r,'changed',asof=96,defer=True);new=tape(r,'changed',asof=120,defer=True)
    later=native(r,new); earlier=native(r,old);u=dev[1]
    encode=lambda tape:sha(json.dumps(tape,separators=(',',':')).encode())
    need(new==tape(r,'changed') and old!=new and old==tape(r,'changed',asof=96,defer=True),'as-known')
    return {'schema':'og.drift-independent.public-dev-result/1','world_sha256':sha((H/'worlds.json').read_bytes()),'unit':'distinct authored 96-day root; not independent turns or statistical generalization',
      'calibration':{'clean_roots':len(cal),'allowed_alerted_roots':1,'window8_false_roots_by_min_count':rates,'selected_min_count':threshold,'native_false_roots_fixed_default':native_cal,'native_and_selected_window_met_budget':native_cal<=1 and rates[threshold]<=1},
      'dev':{'clean_roots':len(dev),'native_clean_alerted':cf_n,'window8_clean_alerted':cf_w,'budget_met_by_both_dev':max(cf_n,cf_w)<=1,'native':summarize(rows,'native'),'window8':summarize(rows,'window8'),'by_mechanism':{k:{m:summarize([v for v in rows if v['pattern']==k],m) for m in ('native','window8')} for k in sorted(set(r['pattern'] for r in dev))},'per_root':rows},
      'marks_only':{'paired_clean_roots':len(rows),'first_behavioral_alarm_changed':sum(x['mark_control']['native_clean_first']!=x['mark_control']['marked_first'] for x in rows),'native_behavioral_peak_changed':sum(not x['mark_control']['peak_score_stays_equal'] for x in rows),'style_only_alarm_on_mark_no_proposal_roots':sum(bool(x['mark_control']['book_only_alarm_days']) for x in rows),'max_observed_distance_increase':max(x['mark_control']['max_increase_in_book_distance'] for x in rows)},
      'late_registration':{'root':r['root'],'effective_horizon':'days 1..96 at both knowledge cuts','earlier':{'known_day':96,'tape_sha256':encode(old),**earlier},'later':{'known_day':120,'tape_sha256':encode(new),**later},'unaffected_root':u['root'],'unaffected_identical_tape':tape(u,'changed',asof=96)==tape(u,'changed',asof=120),'scope':'input fact availability on authored action tape; no signed amendment; a retrospective signal is not an alert delivered at the older effective date'},
      'new_world_lawful_signed_change':{'status':'not_measured','reason':'no independently enrolled signed purposes/amendments for new offices; no remapping/re-signing of unrelated museum data'},'model_calls':0,'trades':0}
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True,ensure_ascii=False))
