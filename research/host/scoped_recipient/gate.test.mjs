import test from 'node:test';
import assert from 'node:assert/strict';
import {select,sha,TOOL} from './gate.mjs';

const data=Buffer.from('fictional source');
const t={id:'nonce-B',scope:'scope-A',stream:'writer-A',seq:3,head:'a'.repeat(64),claim:'x',at:3,
         source:'row2',revision:'r2',digest:sha(data),bytes:data.length};
const q={key:'x',revision:'r2',source_id:'row2',source_field:'body',encoding:'UTF-8',dependencies:[],
         start:0,end:data.length,source_sha256:t.digest,span_sha256:t.digest,quote:data.toString()};
const valid={id:t.id,role:'tool',name:TOOL,dto:{schema:'orderguard.memory.current-evidence/v1',
  status:'EVIDENCE_RESOLVED',authorizes_action:false,scope:t.scope,stream:t.stream,
  sampled_writer_frontier:{sequence:t.seq,head_sha256:t.head},
  evidence:{status:'EVIDENCE_RESOLVED',authorizes_action:false,scope:t.scope,known_cut:t.seq,
  valid_at:t.at,requested:[t.claim],proofs:[q]}}};
test('even identical bytes in an old callback are insufficient',()=>{
  assert.equal(select([valid],t,false),null);
  assert.equal(select([{...valid,id:'old'}],t,true),null);
  assert.equal(select([valid,valid],t,true),null);
  assert.deepEqual(select([{...valid,id:'old'},valid],t,true),data);
});
test('reject wrong role, name, scope, head, effective time, key or proof bytes',()=>{
  for(const change of [
    c=>c.role='assistant',c=>c.name='other',c=>c.dto.scope='scope-B',c=>c.dto.stream='writer-B',
    c=>c.dto.sampled_writer_frontier.head_sha256='b'.repeat(64),c=>c.dto.evidence.known_cut=2,
    c=>c.dto.evidence.valid_at=4,c=>c.dto.evidence.requested=['y'],c=>c.dto.authorizes_action=true,
    c=>c.dto.evidence.proofs[0].quote+='!',c=>c.dto.evidence.proofs[0].source_id='foreign',
    c=>c.dto.evidence.proofs[0].dependencies=[{key:'unshipped'}],c=>c.dto.evidence.proofs=[]]){
    const c=structuredClone(valid);change(c);assert.equal(select([c],t,true),null);
  }
});
