"""Native read-only exporter, not the S0 candidate. Restricted to earlier closed synthetic fixtures."""
import hashlib,json,os,shutil,sqlite3,subprocess,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent;F=D/'frozen';P=D.parent/'independent_native_run1';ROOT=D.parents[3]
def h(b):return hashlib.sha256(b).hexdigest()
def freeze():
 m=(F/'manifest.json').read_bytes();assert h(m)=='794d8b6c811459081df00a9ab1d5eb835d479ae77a76c5dbbba1e3165ed73c4b';j=json.loads(m)
 assert h((F/'cases.json').read_bytes())==j['cases.json']
 for name,ch in j['sources'].items():assert h((P/name).read_bytes())==ch
 return j
def run():
 pin=freeze();out=D/'native_exports';out.mkdir(exist_ok=True);hashes={}
 with tempfile.TemporaryDirectory() as td0:
  td=Path(td0).resolve();pr=f'(version 1) (allow default) (deny network*) (deny file-write*) (allow file-write* (subpath "{td}"))'
  cmd=(td/'export.cjs');cmd.write_text("const {require:load}=require('tsx/cjs/api'); const [mod,db]=process.argv.slice(2);const {exportLedger}=load(mod,__filename); process.stdout.write(JSON.stringify(exportLedger(db,()=>new Date('2026-12-09T00:00:00.000Z')))+'\\n');")
  for fn,name in [('A','paper.sqlite'),('B','paper-b.sqlite')]:
   # Copy only as a byte-for-byte source; immutable original never handed to Node FD.
   source=P/name
   for extra in ('-wal','-journal'):assert not Path(str(source)+extra).exists() or Path(str(source)+extra).stat().st_size==0
   copy=td/name;shutil.copyfile(source,copy);assert h(copy.read_bytes())==pin['sources'][name]
   c=subprocess.run(['/usr/bin/sandbox-exec','-p',pr,'/opt/homebrew/bin/node','--no-warnings',str(cmd),str(ROOT/'receiver/core/ledger-files.ts'),str(copy)],env={'PATH':'/opt/homebrew/bin:/usr/bin:/bin','TMPDIR':str(td),'TZ':'UTC','NODE_PATH':str(ROOT.parent/'orderguard/node_modules'),'TSX_DISABLE_CACHE':'1'},cwd=td,capture_output=True,timeout=8)
   if c.returncode:raise RuntimeError(c.stderr[:650].decode())
   j=json.loads(c.stdout);assert j['verification']['ok'];assert j['verification']['head']=={'seq':pin['scope_data'][name]['seq'],'hash':pin['scope_data'][name]['head']}
   assert j['meta']['mandate_id']==pin['scope_data'][name]['mandate_id']
   p=out/(fn+'.json');assert not p.exists() or p.read_bytes()==c.stdout;p.write_bytes(c.stdout);hashes[fn]=h(c.stdout)
 freeze()
 report=dict(meaning='genuine native read-only exports from byte copies of closed originals; exportedAt fixed for reproducibility, NOT a time of receipt or licensing',exporter='receiver/core/ledger-files.ts::exportLedger',exporter_sha256=h((ROOT/'receiver/core/ledger-files.ts').read_bytes()),no_network='per-process macOS sandbox deny network, no source file writes',closed_source_manifest='794d8b6c811459081df00a9ab1d5eb835d479ae77a76c5dbbba1e3165ed73c4b',exports=hashes)
 (out/'MANIFEST.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':run()
