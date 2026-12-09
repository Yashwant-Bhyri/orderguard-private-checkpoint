'use strict';
// Offline fixture. No private keys written, no broker/price/user/credential services.
const A=require('./adapter.cjs'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {DatabaseSync}=require('node:sqlite');
const F=require('../paper_shared_capacity_eval_v1/fixture.json'), NOW=Date.parse(F.day_utc+'T12:00:00Z');
const pub=k=>k.export({type:'spki',format:'pem'});
const put=(d,n,v)=>fs.writeFileSync(path.join(d,n),typeof v==='string'?v:JSON.stringify(v,null,2)+'\n',{flag:'wx'});
function create(d){
  const issuer=crypto.generateKeyPairSync('ed25519'),trusted=pub(issuer.publicKey);
  const pools=Object.entries(F.pools).map(([pool_id,p])=>({pool_id,owner_id:p.owner,account_id:p.account,epoch:p.epoch,day:F.day_utc,currency:F.currency,cap_minor:p.ceiling,symbol:'SYN'}));
  const members=[['red','pool-P'],['blue','pool-P'],['green','pool-Q'],['p-opening','pool-P'],['q-opening','pool-Q']];
  const clients=new Map, grants=members.map(([mandate_id,pool_id])=>{
    const k=crypto.generateKeyPairSync('ed25519'),p=pools.find(t=>t.pool_id===pool_id);
    const grant={mandate_id,caller_id:'caller-'+mandate_id,pool_id,owner_id:p.owner_id,account_id:p.account_id,epoch:p.epoch,day:p.day,currency:p.currency,child_cap_minor:mandate_id==='green'?6600:6500,order_cap_minor:6500,public_key:pub(k.publicKey)};clients.set(mandate_id,{grant,key:k.privateKey});return A.sign(issuer.privateKey,'child-delegation/1',grant)});
  const bundle=A.sign(issuer.privateKey,'pool-enrollment/1',{issuer:'isolated-paper-v1',pools,children:grants});A.install(d,bundle,trusted);put(d,'issuer.pem',trusted);put(d,'enrollment.json',bundle);
  fs.mkdirSync(path.join(d,'requests'));const append=(original_id,mandate_id,quantity,price_minor,patch={})=>{const c=clients.get(mandate_id);const {caller_id,account_id,owner_id,epoch,day,currency}=c.grant;
    const a={original_id,mandate_id,caller_id,account_id,owner_id,epoch,day,currency,symbol:'SYN',side:'buy',order_type:'limit',quantity,price_minor,...patch};put(path.join(d,'requests'),original_id+'.json',A.sign(c.key,'paper-request/1',a))};
  for(const [n,p] of Object.entries(F.proposals))append(n,p.mandate,p.quantity,p.price_cents);
  append('prior-P','p-opening',4,500);append('prior-Q','q-opening',1,500);
  append('child-over','green',1,200);append('rollback','green',1,10);
  append('stale','green',1,20,{epoch:'Q-previous'});append('raw-bypass','red',13,500);
}
const nap=a=>Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,a);
const getfile=p=>JSON.parse(fs.readFileSync(p));
function syncBarrier(d,party,fields){
  const e=A.read(d,'enrollment.json');assert(e.parties.includes(party));
  const putMarker=(k,x)=>{const n=path.join(d,k+'.json'),tmp=n+'.'+process.pid;fs.writeFileSync(tmp,JSON.stringify(x),{flag:'wx'});fs.linkSync(tmp,n);fs.unlinkSync(tmp)};
  const wait=k=>{const deadline=Date.now()+20000;let n=path.join(d,k+'.json');while(!fs.existsSync(n)){if(Date.now()>deadline)throw Error('barrier timeout '+k);nap(5)}return getfile(n)};
  assert(fields.preview.individually_eligible);
  putMarker('ready-'+party,{epoch:e.epoch,party,pid:process.pid,fields});
  const c=wait('challenge');assert.equal(c.epoch,e.epoch);putMarker('ack-'+party,{party,epoch:e.epoch,pid:process.pid,nonce:c.nonce});
  assert.deepEqual(wait('release'),c);
}
function run(d,n,barrier,opt){
  assert.match(n,/^[a-zA-Z0-9-]+$/);
  const [b,k,a]=[A.read(d,'enrollment.json'),fs.readFileSync(path.join(d,'issuer.pem'),'utf8'),A.read(d,'requests/'+n+'.json')];
  try{return A.attempt(d,b,k,a,NOW,{beforeCommit:x=>{if(barrier)syncBarrier(barrier,x.mandate,x)},faultAfterInsert:opt==='fault'})}
  catch(err){if(n==='stale' && err.message.includes('scope:epoch'))return {original:n,source:'signed intake',native_kind:'ineligible_epoch',native_commit_called:false,charged_by_this_call_minor:0};throw err}
}
function snap(d){const db=A.open(d,true);try{return {source:'direct read-only of native R5 paper_orders',rows:db.prepare('SELECT o.idempotency_key original,o.order_id,o.intent_hash,o.budget_notional_minor cents,o.budget_key,e.mandate_id,e.pool_id FROM paper_orders o LEFT JOIN cap_enrolled e ON e.original_id=o.idempotency_key ORDER BY o.idempotency_key').all(),pools:db.prepare('SELECT p.pool_id, p.cap_minor, COALESCE((SELECT sum(o.budget_notional_minor) FROM paper_orders o WHERE o.budget_key=p.budget_key AND o.cancelled=0),0) used_minor FROM cap_pool p ORDER BY p.pool_id').all()}}finally{db.close()}}
if(require.main===module){let [mode,d,n,barrier,opt]=process.argv.slice(2);
  if(mode==='create')create(d);
  else if(mode==='attempt')console.log(JSON.stringify(run(d,n,barrier==='-'?null:barrier,opt)));
  else if(mode==='snapshot')console.log(JSON.stringify(snap(d)));
  else throw Error('create DIR | attempt DIR ORIGINAL [BARRIER|-] [fault] | snapshot DIR');}
