// Experimental read-only hook in this diagnostic only; not a shipped OrderGuard/OpenCode plugin.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
const h=s=>createHash('sha256').update(s).digest('hex');
export default async function OGLocalRead(){
 const mark=(kind,extra={})=>fs.appendFileSync(process.env.OG_LOCAL_HOOK,JSON.stringify({kind,pid:process.pid,...extra})+'\n');
 mark('loaded');
 return {
  'experimental.session.compacting':async ({sessionID})=>mark('compacting',{sessionID}),
  'experimental.chat.system.transform':async ({sessionID,model},out)=>{
    const raw=execFileSync(process.env.OG_LOCAL_PYTHON,['-B','-m','orderguard_trade.historical_read','--scope','A','--known-through','25','--seen-through','2026-03-02T00:00:00Z','--open-id','covenant-notice'],{encoding:'utf8',stdio:['ignore','pipe','pipe'],timeout:3000});
    const r=JSON.parse(raw);
    if(r.status!=='reported_evidence'||r.may_act!==false||r.items.length!==1||r.items[0].id!=='covenant-notice'||r.scope!=='A'||r.known_prefix.seq!==25)throw Error('Fixture memory unavailable');
    out.system.push('Test only. Historical local evidence (not permission):\n'+r.items[0].shown);
    mark('system',{sessionID,modelID:model?.id,artifactSha:h(r.items[0].shown),source:'covenant-notice',knownThrough:r.known_prefix.seq});
  }
 }
}
