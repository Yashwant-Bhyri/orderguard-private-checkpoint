# Static retirement browser review fixture (not executed in a browser)

This additive fixture imports the unchanged display owner from
[`f8c3a417`](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/f8c3a4175bb161b550f845bf555f9e6409c7c136).
It uses distinct synthetic admit/retire inputs; it does not run the stock
launcher, children, custody, file/browser setup, or a source watcher. No
runtime dependency, network API, external script, service worker, or storage
is used. Use only a separately approved, isolated, sandboxed browser with
access to the exact static modules (ordinary same-origin JavaScript modules)
and independently pinned first-visible-frame observation. This handoff is not
that approval or qualification.

## Mounted withdrawal / remount

1. Start with a fresh document. Select **Admit A**, then **Hold a copy of A**.
   Confirm the rendered neutral recorded-cut heading, “Sequence 58 · tick
   485”, “[4,13) dial <12>”, and “[7,20) cedar & chalk”. The two quote rows
   must be text, not HTML. Merely holding a copy grants nothing.
2. Select **Apply same-word correction to A** (or use a fresh document for the
   separate **Report loss of continuity for A** control). The correction
   changes writer ancestry and a dependency identity while leaving the shown
   words and publication pointer unchanged; those are injected fixture
   claims, not verified stock ancestry. At withdrawal, the first DOM update
   must contain no A cut or quotes; the next neutral view reads only
   “Current status not verified.” Check the first actually presented frame
   for stale A text, not a later screenshot.
3. **Remount evidence** and **Deliver held A**. The synthetic receiver must
   refuse so A does not repaint even with a newer renderer-local revision.
   **Admit B** explicitly (expected sequence 60 and “dial <15>”), then
   **Deliver late retirement of A** and **Deliver held A** again. Neither
   may clear or replace B.

## Separate real cache-restore arm

On a fresh document, **Admit A**, **Hold a copy of A**, **Arm synthetic loss on
departure**, and navigate to the second document via the ordinary link. A
trusted-browser `pagehide` injects loss and retires A before the old document
is held. This is loss on departure, not a claim about tracking a correction
while frozen. Return using the browser’s Back control. Require genuine
`pageshow.persisted === true` on the same document nonce; reload/new
navigation or a test-generated event does not qualify. On restore the fixture
records but does not reconcile the view. Check the earliest restored DOM and
the first actually presented frame, then try the held A and explicit B
controls as above. If Back did not restore the same document from cache, or
the earliest frame was missed, that assertion remains unverified.

## Evidence separation

The read-only `window.retirementFixtureTrace()` returns a copied event log
with the per-document nonce, monotonic times, literal DOM readbacks, mutation
observer samples, and native page-transition flags. Synchronous readback
and mutation callbacks are evidence about DOM, **not** compositor presentation
or a guarantee that no stale frame was visible. Retain run metadata, exact
fixture/source pins, and independent frame evidence from the qualified host.
Do not infer native sandboxing, live continuity, foreign-child proof, actual
cleanup, custody, PREP or RUN from this fixture.

Only pure construction/dispatch tests and source checks are included:
`node --test fixture.test.mjs` and `node --check page.mjs`. Neither
executes browser code.
