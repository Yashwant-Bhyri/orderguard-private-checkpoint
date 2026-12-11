import assert from "node:assert/strict";
import test from "node:test";
import {createOperatorSurface} from "./surface.mjs";

test("a completed older verified result cannot repaint a newer nonverified result", () => {
  const view={children:[],ownerDocument:{createElement:()=>({})},
              replaceChildren(...nodes){this.children=nodes;}};
  const surface=createOperatorSurface(view);
  const old=surface.begin();
  const current=surface.begin();
  assert.equal(surface.complete(current,{kind:"evidence",headline:"Evidence withheld."}),true);
  assert.equal(surface.complete(old,{kind:"evidence",headline:"Pending · verified current evidence.",
    committed_seq:6,effective_tick:507,required:[{start:0,end:3,quote:"old"},{start:0,end:3,quote:"tap"}]}),false);
  assert.equal(surface.complete(undefined,{kind:"evidence",headline:"Pending · current evidence unavailable."}),false);
  assert.equal(view.children[0].textContent,"Evidence withheld.");
  surface.begin();
  assert.deepEqual(view.children,[]);
});
