"""Read-only admission of original model-visible files. No label or prior runtime imports."""
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,re,sys
VERSION='og.selected-public-evidence.admission/v1'
ORIGINAL_MANIFEST_PIN='9ba049af67bb384e2f1a95593e1022babddadb558f98b45ceaa41566613f9dc8'
LIMIT='Only byte-for-byte reproduction of the selected export. No claim that all sources were obtained, a recorded assertion is correct, an obligation settled, or any actor can act.'
def sha(b):return hashlib.sha256(b).hexdigest()
def iso(s):
 if type(s)!=str or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',s):raise ValueError('bad_timestamp')
 return datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
def classify(recorded,effective,known_by,decision_at):
 if iso(recorded)>iso(known_by):raise ValueError('source_not_known_by_cutoff')
 return 'known_not_yet_effective' if iso(effective)>iso(decision_at) else 'known_effective_date_reached_not_adjudicated'
def one_json(bs):
 def unique(ps):
  a={}
  for k,v in ps:
   if k in a:raise ValueError('ambiguous_json')
   a[k]=v
  return a
 return json.loads(bs,object_pairs_hook=unique)
def req(ok,reason):
 if not ok:raise ValueError(reason)
def localfile(root,relative):
 p=PurePosixPath(relative)
 req(not p.is_absolute() and p.as_posix()==relative and len(p.parts)>0 and '..' not in p.parts,'invalid_relative_file')
 f=root
 for elem in p.parts:
  f=f/elem;req(not f.is_symlink(),'symlink_not_supported')
 req(f.is_file(),'declared_file_missing')
 return f
def admit(public,case_id,trusted_manifest_sha256,*,requested_book=None,requested_known_by=None,requested_decision_at=None):
 # No outside network or discovery: only the given public root/manifest and single case directory.
 result={'schema':VERSION,'case_id':case_id,'manifest_pin':trusted_manifest_sha256,'scope':None,'packet_sha256':None,'evidence':[],'boundary':LIMIT,'action':'none'}
 try:
  req(type(case_id)==str and bool(re.fullmatch('[a-f0-9]{14}',case_id)),'unsupported_case_identifier')
  req(type(trusted_manifest_sha256)==str and bool(re.fullmatch('[a-f0-9]{64}',trusted_manifest_sha256)),'missing_or_invalid_external_pin')
  req(not public.is_symlink() and public.is_dir(),'unsupported_public_root')
  raw=localfile(public,'manifest.json').read_bytes();req(sha(raw)==trusted_manifest_sha256,'manifest_pin_mismatch')
  mm=one_json(raw);req(type(mm) is list and all(type(m)==dict and type(m.get('case_id'))==str for m in mm) and len({m['case_id'] for m in mm})==len(mm),'ambiguous_manifest')
  m=next((r for r in mm if r['case_id']==case_id),None);req(m is not None,'case_not_in_manifest')
  case=public/case_id;req(not case.is_symlink() and case.is_dir(),'case_missing')
  buf=localfile(case,'packet.json').read_bytes();req(sha(buf)==m['packet_sha256'] and len(buf)==m['packet_bytes'],'packet_mismatch')
  q=one_json(buf);req(q['case_id']==case_id and type(q['book'])==str and q['book'] and type(q['question'])==str,'case_or_scope_mismatch');known=q['known_by'];decision=q['decision_at'];iso(known);iso(decision)
  req(all(x is None or x==v for x,v in [(requested_book,q['book']),(requested_known_by,known),(requested_decision_at,decision)]),'request_scope_or_cut_mismatch')
  rows=q['records'];req(type(rows)==list and len(rows)==m['selected_source_versions'],'selected_membership_mismatch')
  declared={'packet.json'};ids=set();items=[];total=0
  for r in rows:
   req(r['book']==q['book'],'wrong_book');req(type(r['id']) is str and r['id'] not in ids,'duplicate_or_invalid_source_id');ids.add(r['id'])
   rel=r['relative_path'];req(type(rel)==str and rel not in declared,'duplicate_or_invalid_source_file');declared.add(rel)
   f=localfile(case,rel);b=f.read_bytes();req(type(r['text']) is str and r['text'].encode()==b and sha(b)==r['sha256'] and r['byte_span']==[0,len(b)],'source_file_mismatch')
   temporal=classify(r['recorded_at'],r['effective_at'],known,decision)
   items.append({'id':r['id'],'relative_path':rel,'source_sha256':r['sha256'],'recorded_at':r['recorded_at'],'effective_at':r['effective_at'],'temporal_class':temporal})
   total+=len(b)
  req(total==m['source_text_bytes'],'source_byte_total_mismatch')
  files=set()
  for f in case.rglob('*'):
   req(not f.is_symlink(),'symlink_not_supported')
   if f.is_dir():continue
   req(f.is_file(),'unsupported_file_entry');files.add(f.relative_to(case).as_posix())
  req(files==declared,'unselected_files_in_case_mount')
  result.update(status='admitted_selected_set',reason=None,scope={'book':q['book'],'known_by':known,'decision_at':decision},packet_sha256=m['packet_sha256'],evidence=items)
 except (KeyError,TypeError,ValueError,UnicodeError,OSError) as e:
  clean=str(e)
  result.update(status='unsupported',reason=clean if re.fullmatch('[a-z_]+',clean) else 'invalid_or_unreadable_export')
 return result
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--public',type=Path,required=True);a.add_argument('--case',required=True);a.add_argument('--trusted-manifest-sha256',required=True);a.add_argument('--book');a.add_argument('--known-by');a.add_argument('--decision-at');a.add_argument('--summary',action='store_true')
 p=a.parse_args();r=admit(p.public,p.case,p.trusted_manifest_sha256,requested_book=p.book,requested_known_by=p.known_by,requested_decision_at=p.decision_at)
 if p.summary:r={k:v for k,v in r.items() if k!='evidence'}
 sys.stdout.buffer.write(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()+b'\n');raise SystemExit(0 if r['status']=='admitted_selected_set' else 2)
