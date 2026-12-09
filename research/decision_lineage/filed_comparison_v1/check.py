"""Black-box CLI checks against serialized healthy and contrary inputs, using existing shared rules."""
from compare import HERE,shared,stamp,contract,ACT,DIFF,U
from datetime import date
import subprocess,sys,tempfile,json,copy
from pathlib import Path
P=HERE/'compare.py';cut=date(2024,11,1)
def cli(*args,rc=0):
    prog=[sys.executable,'-B',str(P),*map(str,args)]
    sb=Path('/usr/bin/sandbox-exec')
    if sb.exists():prog=[str(sb),'-p','(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))',*prog]
    result=subprocess.run(prog,capture_output=True,text=True,timeout=15)
    assert result.returncode==rc,(result.returncode,result.stdout,result.stderr)
    return json.loads(result.stdout)
def rekey(row):return stamp({k:v for k,v in row.items() if k!='id'})
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'cache.json'
    def store(obj):path.write_text(json.dumps(obj))
    frozen=json.loads((HERE/'cache.json').read_bytes()); packet=cli('make');assert packet==frozen
    store(packet);accepted=cli('show',path)
    assert accepted==json.loads((HERE/'displayed.json').read_bytes()) and accepted['value_major_USD']==7750000000
    noactual=cli('show',path,'--requested',ACT,rc=2);norate=cli('show',path,'--requested','annualized_run_rate',rc=2)
    assert noactual['reason']==norate['reason']=='reported number is not the requested measure'
    unavailable=cli('make','--as-known','2024-10-31',rc=2);assert unavailable['reason']=='NO_VISIBLE_FY2024_REPORTED_FIGURE'
    # Stale actual amount hidden under original version ID.
    ref=packet['receipt']['operands'][0]['id']; stale=copy.deepcopy(packet);stale['nodes'][ref]['value']-=1;store(stale)
    bad=cli('show',path,rc=2);assert bad['reason']=='operand ID does not match actual version bytes'
    # Same numeric amount, independently keyed but its declared type is an annualized run rate.
    notfact=copy.deepcopy(packet);old=notfact['nodes'].pop(ref);old['quantity_type']='annualized_run_rate';old['unit']='USD_major_units_per_annualized_year'
    fake=rekey(old);notfact['nodes'][fake['id']]=fake;w=notfact['receipt']
    w['operands'][0]={'type':fake['quantity_type'],'unit':fake['unit'],'id':fake['id']};notfact['receipt']=rekey(w);store(notfact)
    assert fake['value']==packet['nodes'][ref]['value']
    badtype=cli('show',path,rc=2);assert badtype['reason']=='operand semantic type or dimension mismatch'
    # Correct hash+type+math is not enough: a fully re-keyed, internally consistent different source body.
    altered=copy.deepcopy(packet);old=altered['nodes'].pop(ref);old['value']-=1;rev=rekey(old);altered['nodes'][rev['id']]=rev
    refs=[rev['id'],altered['receipt']['operands'][1]['id']]
    altered['receipt'],_=shared.build(contract(cut),refs,altered['nodes']);store(altered)
    dom=cli('show',path,rc=2);assert dom['reason']=='CACHE_DOES_NOT_MATCH_ENROLLED_SOURCE_VERSIONS_OR_CUT'
print(json.dumps({'checkout_cached_receipt':accepted['receipt_id'],'known_day':str(cut),'amount_USD':accepted['value_major_USD'],'contrary_controls':{'stale_operand':bad,'equal_numeric_run_rate_as_operand':badtype,'recomputed_receipt_on_inauthentic_cached_amount':dom,'different_output_meaning_actual':noactual,'different_output_meaning_rate':norate,'before_publication':unavailable}},indent=2))
