import hashlib,json
from datetime import datetime,timezone
def cb(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
def digest(x):return hashlib.sha256(cb(x)).hexdigest()
def ts(day):return f'2025-06-{day:02}T12:00:00Z'
def valid_time(t):
 return type(t)==str and datetime.strptime(t,'%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%dT%H:%M:%SZ')==t
def scope(room='North',unit='single-folio'):return {'depot':'Cairn Archives','room':room,'sku':'Ochre blank folio','unit':unit}
def ref(r):return {'id':r['id'],'rev':r['rev'],'sha256':digest(r)}
def dump(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(cb(x)+b'\n')
