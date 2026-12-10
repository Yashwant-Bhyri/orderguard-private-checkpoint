// Run with Node's test runner under the joined fixture's localhost-only sandbox.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { once } from "node:events";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createInterface } from "node:readline";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const runner = fileURLToPath(new URL("./stock_fixture.mjs", import.meta.url));
const SETUP = { http_requests: 3, post_requests: 3, proposal_posts: 3, forwarded_proposal_posts: 3,
  native_held_responses: 3, by_book: { target: 2, foreign: 1 } };
const sha = (path) => createHash("sha256").update(readFileSync(path)).digest("hex");

for (const inject of [false, true]) {
  test(inject ? "the same stopped ingress detects and refuses a deliberate POST" :
    "all three setup posts reach stock and the untouched read window records zero HTTP", { timeout: 35_000 }, async (t) => {
    const tmp = mkdtempSync(join(tmpdir(), "og-ingress-test-"));
    const child = spawn(process.execPath, [runner, "--out", join(tmp, "paper"), "--observe-ingress"],
      { cwd: tmp, env: { TMPDIR: tmp, PATH: process.env.PATH }, stdio: ["pipe", "pipe", "pipe"] });
    const done = once(child, "exit");
    let stderr = "";
    child.stderr.on("data", (chunk) => { stderr += chunk; });
    t.after(async () => {
      if (child.exitCode === null && child.signalCode === null) child.kill("SIGTERM");
      await done;
      rmSync(tmp, { recursive: true, force: true });
    });
    const lines = createInterface({ input: child.stdout })[Symbol.asyncIterator]();
    const first = await lines.next();
    assert.ok(!first.done, stderr);
    const manifest = JSON.parse(first.value);
    assert.deepEqual(manifest.ingress.setup, SETUP);
    assert.equal(manifest.books.target.preState.heldNotionalCents, 50000);
    assert.equal(manifest.books.foreign.preState.heldNotionalCents, 20000);
    assert.equal(manifest.books.target.preState.filledNotionalCents, 0);
    assert.equal(manifest.books.foreign.preState.filledNotionalCents, 0);
    for (const label of ["target", "foreign"]) {
      assert.equal(sha(manifest.books[label].ledger), manifest.books[label].preState.ledgerSha256);
    }

    if (inject) {
      const seen = await fetch(manifest.ingress.url + "/propose", {
        method: "POST", body: "{}", signal: AbortSignal.timeout(3000),
      });
      assert.equal(seen.status, 409);
    }
    child.stdin.end("finish\n");
    const final = await lines.next();
    assert.ok(!final.done, stderr);
    const read = Number(inject);
    assert.deepEqual(JSON.parse(final.value), { schema: "og.joined.paper-ingress-read/v1", setup: SETUP,
      read: { http_requests: read, post_requests: read, proposal_posts: read } });
    assert.equal((await done)[0], 0, stderr);
    for (const label of ["target", "foreign"]) {
      assert.equal(sha(manifest.books[label].ledger), manifest.books[label].preState.ledgerSha256);
    }
  });
}
