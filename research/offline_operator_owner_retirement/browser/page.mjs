import {createFixture, correction, loss} from "./fixture.mjs";

const host = document.querySelector("#evidence-host");
const status = document.querySelector("#status");
const docNonce = crypto.randomUUID();
document.querySelector("#document-nonce").textContent = docNonce;
const records = [];
let ordinal = 0, localRenderRevision = 0;
const fixture = createFixture(), {pane} = fixture;
let a = null, b = null, mount = null, held = null, retired = false, armDeparture = false;

const rowsOf = area => [...area.children].map(n => ({tag:n.localName, text:n.textContent}));
const currentRows = () => [...host.querySelectorAll("section")].flatMap(rowsOf);
function trace(event, facts = {}) {
  records.push({ordinal:++ordinal, time:performance.now(), documentNonce:docNonce,
    localRenderRevision, event, ...facts, rows:currentRows()});
}
Object.defineProperty(window, "retirementFixtureTrace", {
  value: () => structuredClone(records), writable:false, configurable:false,
});

const equivalent = (node, rows) => node.childNodes.length === rows.length && rows.every(
  ({tag,text}, i) => {
    const el = node.childNodes[i];
    return el.nodeType === Node.ELEMENT_NODE && el.localName === tag &&
      el.childNodes.length === 1 && el.firstChild.nodeType === Node.TEXT_NODE && el.textContent === text;
  },
);

function makeSink(area) {
  let last = null;
  const inspect = () => equivalent(area, last?.rows ?? []) ? last : undefined;
  return {
    clear(value, confirm) {
      area.replaceChildren();
      last = null;
      trace("clear-dom-readback", {matches:inspect() === null, sinkRows:rowsOf(area)});
      return confirm(inspect());
    },
    commit(frame, confirm) {
      const nodes = frame.rows.map(({tag,text}) => {
        if (tag !== "p" && tag !== "pre") throw new Error("Unsupported row");
        const node = document.createElement(tag);
        node.textContent = text;
        return node;
      });
      area.replaceChildren(...nodes);
      last = frame;
      trace("commit-dom-readback", {matches:inspect() === frame, sinkRows:rowsOf(area)});
      return confirm(inspect());
    },
    inspect,
    withhold() {
      area.replaceChildren();
      last = null;
      trace("withhold-dom-readback");
    },
  };
}

function mountNewArea() {
  const prior = host.querySelector("section");
  const area = document.createElement("section");
  area.setAttribute("aria-label", "Mounted evidence");
  host.append(area);
  const next = pane.owner.mount(makeSink(area));
  if (!next || (prior && prior.childNodes.length)) throw new Error("Clear/remount not confirmed");
  prior?.remove();
  mount = next;
  localRenderRevision++;
  trace("remount-return");
}
function retire(event, kind) {
  if (!a || retired || b) return;
  const ok = pane.observer.retire(a, kind());
  if (ok) retired = true;
  trace(event, {accepted:ok, ownerState:pane.reader.status()});
}
function action(id, callback) {
  document.querySelector("#" + id).addEventListener("click", () => {
    try { callback(); status.textContent = id + " recorded"; }
    catch (error) { status.textContent = id + " withheld"; trace("fixture-step-error", {control:id, reason:error.message}); }
  });
}

mountNewArea();
new MutationObserver(() => trace("dom-mutation-observer")).observe(host, {subtree:true, childList:true});
action("admit-a", () => { if (!a) { a = fixture.admit(0); trace("admit-a"); } });
action("hold-a", () => {
  if (a && !retired && !b) { held = structuredClone(pane.reader.frame()); trace("hold-a"); }
});
action("correct-a", () => retire("correction", correction));
action("lose-a", () => retire("continuity-lost", loss));
action("remount", mountNewArea);
action("release-a", () => {
  if (!held) throw new Error("No held A frame");
  const accepted = pane.owner.deliver(mount, {...held, revision:localRenderRevision + 1});
  trace("held-a-release", {accepted});
});
action("admit-b", () => {
  if (!a || !retired || b) throw new Error("A must be retired");
  if (!pane.cleanup.confirm(a, "COMPLETE_OBSERVED")) throw new Error("Synthetic cleanup not accepted");
  b = fixture.admit(1);
  trace("admit-b");
});
action("late-a", () => {
  if (!b) throw new Error("First admit B");
  trace("late-a-retirement", {accepted:pane.observer.retire(a, loss())});
});
action("arm-away", () => {
  if (!a || !held || retired) throw new Error("Admit and hold A first");
  armDeparture = true;
  trace("departure-loss-armed");
});

window.addEventListener("pagehide", event => {
  if (!event.isTrusted) return;
  trace("pagehide", {persisted:event.persisted});
  if (armDeparture) {
    armDeparture = false;
    retire("departure-loss", loss);
  }
});
window.addEventListener("pageshow", event => {
  if (event.isTrusted) trace("pageshow", {persisted:event.persisted});
});
