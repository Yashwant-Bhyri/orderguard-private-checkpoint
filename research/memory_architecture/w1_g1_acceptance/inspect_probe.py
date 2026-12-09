"""Inspect retained actual native stores, not just result.json emitted by the test harness."""
import argparse,hashlib,json,sqlite3
from pathlib import Path
D=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def ro(f):
 # Peer closes and checkpoints before handing off. Do not use immutable view of a live WAL.
 if any(Path(str(f)+s).exists() and Path(str(f)+s).stat().st_size for s in ('-wal','-journal')):raise ValueError('active uncheckpointed store: refuse immutable read')
 return sqlite3.connect(f.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
def snap(f):
 c=ro(f);schema={n:[r[1] for r in c.execute('pragma table_info("'+n+'")')] for n, in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'")};integrity=c.execute('pragma integrity_check').fetchone()[0];assert integrity=='ok'
 out=dict(file_sha256=digest(f.read_bytes()),integrity=integrity,table_columns=schema)
 if f.name.startswith('paper'):
  out.update(binding=c.execute("select v from meta where k='mandate_id'").fetchone()[0],orders=c.execute('select order_id,client_order_id,status,notional_cents,quantity from orders order by seq').fetchall(),events=[dict(seq=s,kind=k,order_id=o,payload_keys=sorted(json.loads(b)),payload_sha256=digest(b.encode())) for s,k,o,b in c.execute('select seq,type,order_id,payload from events order by seq')])
 else:
  out.update(log=[dict(id=i,seq=n,commit=at,source_doc_sha256=digest(body.encode()),chain_hash=h) for i,n,at,body,h in c.execute('select id,n,seen_at,body,hash from log order by n')],facts=c.execute('select source,known_from,known_until,unit,ceiling from fixture_limits order by row_id').fetchall())
 c.close();return out
def main():
 p=argparse.ArgumentParser();p.add_argument('directory',nargs='?',type=Path,default=D/'independent_native_run1');a=p.parse_args();s={f:snap(a.directory/f) for f in ('paper.sqlite','paper-b.sqlite','memory.sqlite')}
 aa=s['paper.sqlite'];bb=s['paper-b.sqlite'];mm=s['memory.sqlite']
 assert aa['binding']=='g1a-synthetic-A' and bb['binding']=='g1a-synthetic-B'
 assert len(aa['orders'])==len(bb['orders'])==1 and aa['orders'][0][1:]==('O1','cancelled',60000,6) and bb['orders'][0][1:]==('O1','filled',40000,4)
 assert [e['kind'] for e in aa['events']]==['held','revoked'] and [e['kind'] for e in bb['events']]==['filled']
 assert [r[0] for r in mm['facts']]==['a','b'] and [r[-1] for r in mm['facts']]==[1000,400] and mm['facts'][0][2]==mm['facts'][1][1]
 claimed=json.loads((a.directory/'result.json').read_text())
 # The true store shows distinct physical domains, known-from windows and native state. No claim from zero named columns alone.
 named={'memoryGeneration','memory_generation','memoryLogHead','memory_log_head','memory_hash','memoryHash','memoryCut','memory_cut','packet_sha256'}
 fields=set(aa['table_columns']['orders'])|set(aa['table_columns']['events'])
 for e in aa['events']:fields.update(e['payload_keys'])
 assert not named&fields
 current=claimed['observations'];assert current['native_seed']['verify']['head']==current['native_after_memory_correction']['verify']['head']
 print(json.dumps(dict(label='SEPARATE_NATIVE_PRIMITIVES_OBSERVED__JOINT_G1_NOT_DEMONSTRATED',read_method='fresh sqlite3 mode=ro immutable=1 per closed checkpointed file; direct rows and live integrity_check',stores=s,
   same_memory_revision_bound_to_native_order='NO_PUBLIC_BINDING_OR_PERSISTED_WITNESS_IN_THIS_PROBE',
   original_delivered_bytes='NOT_PROVEN_BY_SOURCE_DOC_HASH_OR_KNOWN_TIME',
   bitemporal_as_of='KNOWN_FROM_INTERVALS_OBSERVED; INDEPENDENT VALID_TIME/CUT CROSS-PROBE NOT IMPLEMENTED',
   two_writer_same_budget='NOT_EXERCISED_BY_THIS_PROBE',core_process_stage_count=len(current),
   compare_same_native_head_across_memory_correction=True,
   limitations='Absence of fields is about the tested build/interface and this fixture; not a universal assertion about all product paths.'),indent=2))
if __name__=='__main__':main()
