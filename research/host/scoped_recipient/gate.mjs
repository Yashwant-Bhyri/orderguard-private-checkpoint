// One read-only, one-claim, full-span fixture. Host owns the expectation, not the tool response.
import {createHash} from 'node:crypto';
export const TOOL='og_read_current_memory_evidence';
export const sha=x=>createHash('sha256').update(x).digest('hex');
export function select(cells, ticket, issuedHere) {
  if(!issuedHere) return null;
  const candidates=cells.filter(c=>c.id===ticket.id);
  if(candidates.length!==1)return null;
  const c=candidates[0], d=c.dto, e=d?.evidence, f=d?.sampled_writer_frontier;
  if(c.role!=='tool'||c.name!==TOOL||d?.schema!=='orderguard.memory.current-evidence/v1'||
    d.status!=='EVIDENCE_RESOLVED'||d.authorizes_action!==false||d.scope!==ticket.scope||d.stream!==ticket.stream||
    f?.sequence!==ticket.seq||f.head_sha256!==ticket.head||e?.status!=='EVIDENCE_RESOLVED'||
    e.authorizes_action!==false||e.scope!==ticket.scope||e.known_cut!==ticket.seq||e.valid_at!==ticket.at||
    !Array.isArray(e.requested)||e.requested.length!==1||e.requested[0]!==ticket.claim||
    !Array.isArray(e.proofs)||e.proofs.length!==1)return null;
  const q=e.proofs[0];
  if(!q||q.key!==ticket.claim||q.revision!==ticket.revision||q.source_id!==ticket.source||
    q.source_field!=='body'||q.encoding!=='UTF-8'||!Array.isArray(q.dependencies)||q.dependencies.length||
    q.start!==0||q.end!==ticket.bytes||q.source_sha256!==ticket.digest||q.span_sha256!==ticket.digest||
    typeof q.quote!=='string'||Buffer.byteLength(q.quote)>512||Buffer.byteLength(q.quote)!==ticket.bytes||
    sha(q.quote)!==ticket.digest)return null;
  return Buffer.from(q.quote,'utf8');
}
