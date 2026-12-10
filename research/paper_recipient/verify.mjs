// Offline recipient v1: a stock held event that is itself the enrolled historical head.
// Standalone Node built-ins. No writer, SQLite, network, parent logs, or producer verdict.
import {createHash, createPublicKey, verify} from "node:crypto";
import {constants, closeSync, fstatSync, openSync, readSync} from "node:fs";
import {isDeepStrictEqual as equal} from "node:util";

const need = condition => { if (!condition) throw Error("unavailable"); };
const sha = bytes => createHash("sha256").update(bytes).digest("hex");
const hex = (s,n) => typeof s === "string" && s.length === n && /^[a-f0-9]+$/.test(s);
const id = s => typeof s === "string" && /^[a-zA-Z0-9._:-]{1,128}$/.test(s);
const seq = n => Number.isSafeInteger(n) && n>0;
const utf8 = b => new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(b);
function bytes(path,max) {
  const fd=openSync(path,constants.O_RDONLY|constants.O_NOFOLLOW|constants.O_NONBLOCK);
  try {
    const st=fstatSync(fd);need(st.isFile() && st.size>0 && st.size<=max);
    const b=Buffer.alloc(st.size+1);let count=0,n;
    while(count<b.length && (n=readSync(fd,b,count,b.length-count,null))>0) count+=n;
    need(count===st.size);return b.subarray(0,count);
  } finally {closeSync(fd)}
}
function record(x,keys) {
  need(x!==null && typeof x==="object" && !Array.isArray(x) && equal(Object.keys(x).sort(),keys.split(" ").sort()));
  return x;
}
function json(b) {
  const s=utf8(b), x=JSON.parse(s);
  // JSON.parse silently overwrites duplicate keys. Count all key tokens before decoding
  // (string tokens consume escapes) versus all decoded properties across the whole tree.
  const tokens=s.match(/"(?:[^"\\]|\\.)*"|:/gu)??[];
  const count=v=>v!==null && typeof v==="object" ? Object.entries(v).reduce((n,[,w])=>n+count(w),Array.isArray(v)?0:Object.keys(v).length) : 0;
  need(tokens.filter(t=>t===":").length===count(x)); return x;
}
function parse(args) {
  const names=["--bundle","--source-pub","--expectation","--expectation-sha256"], opts={};
  need(args.length===8);
  for(let i=0;i<args.length;i+=2){
    const k=args[i];need(names.includes(k) && !Object.hasOwn(opts,k) && typeof args[i+1]==="string" && args[i+1].length>0);opts[k]=args[i+1];
  }
  return opts;
}
function verifyCut(args) {
  const o=parse(args),pin=o["--expectation-sha256"];need(hex(pin,64));
  const wbytes=bytes(o["--expectation"],8192);need(sha(wbytes)===pin);
  const w=record(json(wbytes),"schema scope exactHead reviewId orderId clientOrderId actionHash");
  const s=record(w.scope,"tenantId bookId ledgerId parentId mandateId sourceKeySha256"), h=record(w.exactHead,"seq hash");
  need(w.schema==="og.paper-recipient-held-expectation/v1" && [s.tenantId,s.bookId,s.parentId,s.mandateId,w.orderId,w.clientOrderId].every(id));
  need(hex(s.ledgerId,32) && hex(s.sourceKeySha256,64) && hex(w.reviewId,32) && hex(w.actionHash,64) && seq(h.seq) && hex(h.hash,64));
  // createPublicKey also accepts PRIVATE KEY input. Only accept a single enrolled SPKI public key.
  const pem=utf8(bytes(o["--source-pub"],2048));
  need(/^-----BEGIN PUBLIC KEY-----\r?\n(?:[A-Za-z0-9+/=]+\r?\n)+-----END PUBLIC KEY-----(?:\r?\n)?$/.test(pem));
  const key=createPublicKey(pem);
  need(key.type==="public" && key.asymmetricKeyType==="ed25519" && sha(key.export({format:"der",type:"spki"}))===s.sourceKeySha256);

  const b=record(json(bytes(o["--bundle"],32768)),"schema event"),e=record(b.event,"seq type orderId previousHash payloadBase64 hash");
  need(b.schema==="og.paper-recipient-held-bundle/v1" && e.type==="held" && e.orderId===w.orderId && e.seq===h.seq && e.hash===h.hash &&
    hex(e.previousHash,64) && (e.seq===1 ? e.previousHash==="0".repeat(64) : e.previousHash!=="0".repeat(64)));
  need(typeof e.payloadBase64==="string" && e.payloadBase64.length>0);
  const payload=Buffer.from(e.payloadBase64,"base64");need(payload.toString("base64")===e.payloadBase64 && payload.length<=16384);
  need(sha(Buffer.concat([Buffer.from([e.previousHash,e.seq,"held",e.orderId,""].join("|")),payload]))===h.hash);
  const p=record(json(payload),"clientOrderId symbol side quantity limitPrice trustedPrice notionalCents revision paperHeldReviewV1");
  need(p.clientOrderId===w.clientOrderId && typeof p.symbol==="string" && ["buy","sell"].includes(p.side) &&
    seq(p.quantity) && Number.isFinite(p.limitPrice) && p.limitPrice>0);
  need("og_"+sha(s.mandateId+"|"+p.clientOrderId).slice(0,16)===w.orderId &&
    sha(JSON.stringify({m:s.mandateId,symbol:p.symbol,side:p.side,quantity:p.quantity,limitPrice:p.limitPrice}))===w.actionHash);
  const signed=record(p.paperHeldReviewV1,"body signature"),tag="orderguard.local-paper.held-review.v1";
  const order={orderId:w.orderId,clientOrderId:w.clientOrderId,actionHash:w.actionHash};
  need(equal(signed.body,{type:tag,scope:s,reviewId:w.reviewId,order,held:{seq:e.seq,previousHash:e.previousHash}}));
  const sig=signed.signature;
  need(typeof sig==="string" && /^[A-Za-z0-9_-]{86}$/.test(sig));
  const sigBytes=Buffer.from(sig,"base64url");need(sigBytes.length===64 && sigBytes.toString("base64url")===sig);
  const msg=Buffer.from(JSON.stringify([tag,s.tenantId,s.bookId,s.ledgerId,s.parentId,s.mandateId,s.sourceKeySha256,
    w.reviewId,w.orderId,w.clientOrderId,w.actionHash,e.seq,e.previousHash]));
  need(verify(null,msg,key,sigBytes));
  // No inference about undisclosed predecessor events, account, balances or present authority.
  return {status:"verified_historical_held_event_at_exact_head",identity:{scope:s,reviewId:w.reviewId,...order,heldEvent:h,exactNativeHead:h},
    actionAuthority:false};
}
try {process.stdout.write(JSON.stringify(verifyCut(process.argv.slice(2)))+"\n")}
catch {process.stdout.write(JSON.stringify({status:"unavailable",identity:null,actionAuthority:false})+"\n");process.exitCode=3}
