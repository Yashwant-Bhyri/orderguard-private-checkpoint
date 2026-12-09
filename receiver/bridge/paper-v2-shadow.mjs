// Standalone no-egress reader. Not registered in bridge/serve.mjs or any other production route.
import {DatabaseSync} from 'node:sqlite';
import {existsSync,readFileSync,readSync,lstatSync,realpathSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {parseEnvelope,parseScope,preview,verifiedCut} from '../core/paper-v2-shadow.ts';
const sha=b=>createHash('sha256').update(b).digest('hex');
const must=(v,s)=>{if(!v)throw Error(s)};
function options(argv){
 const o={};for(let n=0;n<argv.length;n+=2){const [k,v]=argv.slice(n,n+2);
   must(['--snapshot','--sha256','--read-scope'].includes(k)&&!(k in o)&&v,'invalid_arguments');o[k]=v}
 must(o['--snapshot']&&/^[a-f0-9]{64}$/.test(o['--sha256']),'snapshot_and_sha256_required');return o;
}
function sidecar(p){for(const suffix of ['-wal','-shm','-journal'])must(!existsSync(p+suffix),'snapshot_has_sidecar_not_closed')}
function checkFile(p,limit){const st=lstatSync(p);must(st.isFile()&&!st.isSymbolicLink()&&st.size>0&&st.size<=limit,'unsupported_fixture_file');return st}
function physical(p,expected){sidecar(p);checkFile(p,32*1024*1024);must(sha(readFileSync(p))===expected,'snapshot_sha256_mismatch')}
function duplicates(text){
 // Preserve duplicate-key detection even for nested objects and escaped key spellings, prior to JSON.parse.
 let i=0;const skip=()=>{while(/\s/.test(text[i]??''))i++};
 const string=()=>{const n=i++;while(i<text.length){const c=text[i++];if(c==='"')return JSON.parse(text.slice(n,i));if(c==='\\')i++}throw Error('unterminated_string')};
 function value(depth){must(depth<32,'json_too_deep');skip();const ch=text[i];
   if(ch==='{'){i++;skip();const seen=new Set();if(text[i]==='}'){i++;return}for(;;){skip();must(text[i]==='"','invalid_object');const k=string();must(!seen.has(k),'duplicate_json_key');seen.add(k);skip();must(text[i++]===':','invalid_object');value(depth+1);skip();if(text[i]==='}'){i++;return}must(text[i++]===',','invalid_object')}}
   if(ch==='['){i++;skip();if(text[i]===']'){i++;return}for(;;){value(depth+1);skip();if(text[i]===']'){i++;return}must(text[i++]===',','invalid_array')}}
   if(ch==='"'){string();return}const m=/^(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/.exec(text.slice(i));must(m,'invalid_json');i+=m[0].length;
 }value(0);skip();must(i===text.length,'trailing_json');return JSON.parse(text)
}
let db;
try{
 const o=options(process.argv.slice(2)),p=resolve(o['--snapshot']),hash=o['--sha256'];
 physical(p,hash);let scope=null;if(o['--read-scope']){checkFile(o['--read-scope'],16384);scope=parseScope(duplicates(readFileSync(o['--read-scope'],'utf8')))}
 const uri=pathToFileURL(realpathSync(p));uri.search='mode=ro&immutable=1';
 db=new DatabaseSync(uri.href,{readOnly:true,allowExtension:false});db.exec('PRAGMA query_only=ON; PRAGMA trusted_schema=OFF;');
 const pre=verifiedCut(db);
 const chunks=[];let total=0;const chunk=Buffer.alloc(16384);for(;;){const n=readSync(0,chunk,0,chunk.length,null);if(!n)break;total+=n;must(total<=512*1024,'fixture_input_too_large');chunks.push(Buffer.from(chunk.subarray(0,n)))}
 const input=new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(chunks));
 const lines=input.split(/\r?\n/).filter(x=>x.trim().length);must(lines.length>0&&lines.length<=500,'empty_or_oversized_fixture_tape');
 const results=lines.map(line=>{must(line.length<=16384,'row_too_large');return preview(db,pre,scope,hash,parseEnvelope(duplicates(line)))});
 const post=verifiedCut(db);must(JSON.stringify(pre)===JSON.stringify(post),'logical_state_changed');
 db.close();db=null;physical(p,hash);for(const r of results)console.log(JSON.stringify(r));
}catch(e){console.error(JSON.stringify({mode:'shadow_read_only',status:'error',reason:String(e.message),grants_authority:false,new_effect:false}));process.exitCode=2}
finally{db?.close()}
