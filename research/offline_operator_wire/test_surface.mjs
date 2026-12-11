import assert from "node:assert/strict";
import test from "node:test";
import {replaceOperatorCard} from "./surface.mjs";

const quote = '<b>https://example.invalid</b>';
const good = {kind:"evidence",headline:"Pending · verified current evidence.",committed_seq:6,effective_tick:507,
  required:[{start:3,end:3+quote.length,quote},{start:0,end:3,quote:"tap"}]};
function sink() {
  return {children:[], ownerDocument:{createElement(tag){
    assert.ok(["p","pre"].includes(tag));
    return {tag,textContent:"",set innerHTML(_) { assert.fail("must not use an HTML parser"); }};
  }}, replaceChildren(...nodes){this.children=nodes;}};
}

test("markup and URL-like evidence is assigned literally, with its exact range", () => {
  const s = sink();
  replaceOperatorCard(s, good);
  assert.equal(s.children[2].tag, "pre");
  assert.equal(s.children[2].textContent, `[3,${3+quote.length}) ${quote}`);
});

test("pending, refusal, failure and unknown all replace verified evidence", () => {
  const s = sink();
  for (const outcome of [
    {kind:"evidence",headline:"Pending · current evidence unavailable."},
    {kind:"evidence",headline:"Evidence withheld."},
    {kind:"launch_failure",code:"OFFLINE_LAUNCH_TIMED_OUT",message:"The offline review timed out. Contact the workflow owner."},
    {kind:"evidence"},
  ]) {
    replaceOperatorCard(s, good);
    replaceOperatorCard(s, outcome);
    assert.equal(s.children.length, 1);
    assert.doesNotMatch(s.children[0].textContent, /example\.invalid|verified current evidence/);
  }
});
