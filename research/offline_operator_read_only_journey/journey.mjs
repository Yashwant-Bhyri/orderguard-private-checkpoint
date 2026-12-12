import { createFixture, correction, loss } from "../offline_operator_owner_retirement/browser/fixture.mjs";

// A synthetic literal pane has its own recorded text, not just a callback echo.
function literalPane() {
  let frame = null;
  let rendered = [];
  const writes = [];
  const read = () => rendered.map(row => ({ ...row }));
  const inspect = () => {
    const expected = frame?.rows ?? [];
    return rendered.length === expected.length && rendered.every(
      ({ tag, text }, i) => tag === expected[i].tag && text === expected[i].text,
    ) ? frame : undefined;
  };
  const replace = (kind, next) => {
    rendered = (next?.rows ?? []).map(({ tag, text }) => {
      if ((tag !== "p" && tag !== "pre") || typeof text !== "string" ||
          /[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]/u.test(text)) {
        throw new Error("Unsafe literal row");
      }
      return { tag, text };
    });
    frame = next;
    writes.push({ kind, rows: read() });
  };
  return {
    sink: {
      clear(_next, confirm) {
        replace("clear", null);
        return confirm(inspect());
      },
      commit(next, confirm) {
        replace("commit", next);
        return confirm(inspect());
      },
      inspect,
      withhold() { replace("withhold", null); },
    },
    read,
    writes,
  };
}

function requireCheck(ok) {
  if (!ok) throw new Error("Synthetic journey not confirmed");
}

const neutral = "Current status not verified.";
function requireNeutral(rows) {
  requireCheck(rows.length === 1 && rows[0].tag === "p" && rows[0].text === neutral);
}

// The returned transcript comes from the sink's observed rows, not fixture identifiers.
export function runJourney() {
  const { pane, admit } = createFixture();
  let view = literalPane();
  let mount = pane.owner.mount(view.sink);
  requireCheck(mount && view.read().length === 0);
  const text = [
    "OrderGuard | Synthetic read-only walkthrough",
    "Fictional fixtures only. No browser, host run, or action.",
    "",
    "1. Review not started",
    "No current evidence.",
  ];
  const show = (title, rows) => text.push("", title, ...rows.map(row => row.text));
  const a = admit(0);
  const initial = view.read();
  requireCheck(initial.length === 4 && initial.filter(row => row.tag === "pre").length === 2);
  const held = JSON.stringify(pane.reader.frame());
  show("2. First review: recorded cut", initial);

  const beforeWithdraw = view.writes.length;
  requireCheck(pane.observer.retire(a, correction()));
  const retirement = view.writes.slice(beforeWithdraw);
  requireCheck(retirement.length === 2 && retirement[0].kind === "clear" &&
    retirement[0].rows.length === 0 && retirement[1].kind === "commit");
  requireNeutral(view.read());
  show("3. Same-word correction: earlier evidence withdrawn", view.read());

  const prior = view;
  view = literalPane();
  mount = pane.owner.mount(view.sink);
  requireCheck(mount && prior.read().length === 0);
  const stale = { ...JSON.parse(held), revision: pane.reader.frame().revision + 1 };
  const beforeDelayed = view.writes.length;
  requireCheck(pane.owner.deliver(mount, stale) === false && view.writes.length === beforeDelayed);
  requireNeutral(view.read());
  show("4. View reopened: delayed earlier evidence refused", view.read());

  requireCheck(pane.cleanup.confirm(a, "COMPLETE_OBSERVED")); // Injected fixture fact only.
  requireCheck(admit(1));
  const newer = view.read();
  requireCheck(newer.length === 4 && newer.filter(row => row.tag === "pre").length === 2 &&
    newer.some((row, index) => row.text !== initial[index].text));
  const beforeLate = view.writes.length;
  requireCheck(pane.observer.retire(a, loss()) === false &&
    pane.owner.deliver(mount, stale) === false && view.writes.length === beforeLate);
  requireCheck(JSON.stringify(view.read()) === JSON.stringify(newer));
  show("5. Next review explicitly opened: late earlier evidence did not change it", view.read());
  return text.join("\n") + "\n";
}
