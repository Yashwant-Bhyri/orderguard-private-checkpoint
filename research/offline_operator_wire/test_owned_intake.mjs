import assert from "node:assert/strict";
import { access, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { setTimeout as pause } from "node:timers/promises";
import { createOperatorIntake } from "./browser_intake.mjs";
import { createOwnedOperatorIntake, mintOwnedLaunch } from "./owned_intake.mjs";

const unavailable = "Pending · current evidence unavailable.";
const frame = JSON.stringify({ headline: unavailable, kind: "evidence" }) + "\n";
const write = (str, fd = 1) =>
  "require('node:fs').writeSync(" + fd + ", " + JSON.stringify(str) + ");";
const pin = (source, cwd = tmpdir(), more = []) =>
  mintOwnedLaunch({ executable: process.execPath, cwd, args: ["-e", source, ...more] });
const own = (source, begin, options = {}) => createOwnedOperatorIntake({
  launch: pin(source, options.cwd, options.more), begin, timeoutMs: options.timeoutMs ?? 3000,
});
const capture = () => {
  const results = [];
  return { results, begin: () => (bytes, code) => { results.push([bytes, code]); } };
};
function panel() {
  const el = {
    content: [],
    ownerDocument: { createElement: tag => ({ tag, textContent: "" }) },
    replaceChildren(...nodes) { this.content = nodes; },
  };
  const intake = createOperatorIntake(el);
  return { begin: () => intake.begin(), text: () => el.content.map(node => node.textContent) };
}
async function scratch(t) {
  const dir = await mkdtemp(join(tmpdir(), "og-owned-child-"));
  t.after(() => rm(dir, { recursive: true, force: true }));
  return dir;
}
async function eventually(check) {
  const deadline = performance.now() + 2500;
  while (performance.now() < deadline) {
    try { return await check(); } catch (error) {
      if (error.code !== "ENOENT") throw error;
    }
    await pause(10);
  }
  assert.fail("Inert child did not reach its test synchronization point");
}
function noPid(pid) {
  assert.throws(() => process.kill(pid, 0), { code: "ESRCH" });
}

test("only an owner-minted one-use capability can configure a no-shell invocation", async () => {
  const { results, begin } = capture();
  assert.throws(() => createOwnedOperatorIntake({ launch: { executable: process.execPath }, begin }),
    /Invalid owner intake/);
  assert.throws(() => mintOwnedLaunch({ executable: "node", cwd: tmpdir() }),
    /Invalid owner launch/);
  const args = ["-e", write("owner-pinned")];
  const launch = mintOwnedLaunch({ executable: process.execPath, cwd: tmpdir(), args });
  args[1] = write("not-owned");
  const owner = createOwnedOperatorIntake({ launch, begin });
  assert.throws(() => createOwnedOperatorIntake({ launch, begin }), /Invalid owner intake/);
  assert.equal(await owner.run({ argv: ["not-owned"] }), "delivered");
  assert.deepEqual(results, [[Buffer.from("owner-pinned"), 0]]);
});

test("split UTF-8 reaches persistent intake only after clean EOF and observed child wait", async t => {
  const cwd = await scratch(t);
  const { begin, text } = panel();
  const raw = Buffer.from(frame);
  const split = raw.indexOf(0xc2) + 1;
  const child = "const fs = require('node:fs');" +
    "const raw = Buffer.from(" + JSON.stringify(raw.toString("base64")) + ", 'base64');" +
    "fs.writeSync(1, raw.subarray(0," + split + "));" +
    "setTimeout(() => {" +
    "fs.writeSync(1, raw.subarray(" + split + ")); fs.closeSync(1);" +
    "fs.writeFileSync('stdout-closed', String(process.pid));" +
    "const gate = setInterval(() => { if (fs.existsSync('exit-allowed')) clearInterval(gate); }, 10);" +
    "}, 30);";
  const owner = own(child, begin, { cwd });
  const result = owner.run();
  const pid = Number(await eventually(() => readFile(join(cwd, "stdout-closed"), "utf8")));
  assert.deepEqual(text(), []);
  await writeFile(join(cwd, "exit-allowed"), "");
  assert.equal(await result, "delivered");
  assert.deepEqual(text(), [unavailable]);
  noPid(pid);
});

test("suffix after a valid-looking prefix and canonical stderr are not painted", async () => {
  const { begin, text } = panel();
  const prefix = own(write(frame) + "setTimeout(() => {" + write("late") + "}, 25);", begin);
  assert.equal(await prefix.run(), "delivered"); // Complete raw byte sequence, not acceptance.
  assert.deepEqual(text(), ["No validated result."]);
  const stderr = own(write(frame, 2), begin);
  assert.equal(await stderr.run(), "delivered"); // Empty stdout was delivered, stderr was not.
  assert.deepEqual(text(), ["No validated result."]);
});

test("a valid-looking frame followed by a signal never gets forwarded", async () => {
  const { results, begin } = capture();
  const owner = own(write(frame) + "process.kill(process.pid, 'SIGTERM');", begin);
  assert.equal(await owner.run(), "unavailable");
  assert.deepEqual(results, [[new Uint8Array(), null]]);
});

test("capture has an inclusive 32 KiB bound and never forwards an overflowing prefix", async () => {
  const { results, begin } = capture();
  const writeN = n => "require('node:fs').writeSync(1, Buffer.alloc(" + n + ", 97));";
  assert.equal(await own(writeN(32768) + "process.exitCode = 2;", begin).run(), "delivered");
  assert.deepEqual(results[0], [Buffer.alloc(32768, 97), 2]);
  assert.equal(await own(writeN(32768) +
    "setTimeout(() => {" + write("x") + "}, 20);", begin).run(), "unavailable");
  assert.deepEqual(results[1], [new Uint8Array(), null]);
});

test("timeout reaps owned wrapper and does not retry or forward bytes already written", async t => {
  const cwd = await scratch(t);
  const { results, begin } = capture();
  const child = "const fs = require('node:fs'); fs.appendFileSync('starts', process.pid+'\\n');" +
    write(frame) + "setInterval(() => {}, 1000);";
  const owner = own(child, begin, { cwd, timeoutMs: 600 });
  assert.equal(await owner.run(), "unavailable");
  const starts = (await readFile(join(cwd, "starts"), "utf8")).trim().split("\n");
  assert.equal(starts.length, 1);
  noPid(Number(starts[0]));
  assert.deepEqual(results, [[new Uint8Array(), null]]);
});

test("supersession never pairs a new closure with older child bytes", async t => {
  const cwd = await scratch(t);
  const { results, begin } = capture();
  const child = "const fs = require('node:fs'); const first = !fs.existsSync('pid-first');" +
    "if (first) {" + write("old prefix") +
    "fs.writeFileSync('pid-first', String(process.pid)); setInterval(() => {}, 1000);" +
    "} else {" + write("fresh second") + "}";
  const owner = own(child, begin, { cwd });
  const earlier = owner.run();
  const pid = Number(await eventually(() => readFile(join(cwd, "pid-first"), "utf8")));
  const later = owner.run();
  assert.equal(await earlier, "superseded");
  assert.equal(await later, "delivered");
  noPid(pid);
  assert.deepEqual(results, [[Buffer.from("fresh second"), 0]]);
});

test("cancel and disposal revoke delivery; a new mount is safe after teardown", async t => {
  const cwd = await scratch(t);
  const { begin, text } = panel();
  const loop = "require('node:fs').appendFileSync('pids', process.pid +'\\n');" +
    write(frame) + "setInterval(() => {}, 1000);";
  const owner = own(loop, begin, { cwd });
  const first = owner.run();
  await eventually(() => access(join(cwd, "pids")));
  assert.equal(await owner.cancel(), true);
  assert.equal(await first, "superseded");
  assert.deepEqual(text(), []);
  const second = owner.run();
  const pids = await eventually(async () => {
    const rows = (await readFile(join(cwd, "pids"), "utf8")).trim().split("\n");
    if (rows.length !== 2) throw Object.assign(new Error(), { code: "ENOENT" });
    return rows.map(Number);
  });
  assert.equal(await owner.dispose(), true);
  assert.equal(await owner.run(), "disposed");
  assert.equal(await second, "superseded");
  pids.forEach(noPid);
  const remount = own(write(frame), begin);
  assert.equal(await remount.run(), "delivered");
  assert.deepEqual(text(), [unavailable]);
});

test("failed spawn provides no executable/diagnostic bytes and no hidden retry", async t => {
  const cwd = await scratch(t);
  const { results, begin } = capture();
  const launch = mintOwnedLaunch({ executable: join(cwd, "no-such-executable"), cwd });
  const owner = createOwnedOperatorIntake({ launch, begin });
  assert.equal(await owner.run(), "unavailable");
  assert.deepEqual(results, [[new Uint8Array(), null]]);
});

test("even a clean wrapper exit cannot deliver while a same-group descendant still lives", async t => {
  const cwd = await scratch(t);
  const { results, begin } = capture();
  const child = "const fs = require('node:fs'); const c = require('node:child_process').spawn(" +
    "process.execPath, ['-e', 'setInterval(() => {}, 1000)'], {stdio: 'ignore'});" +
    "fs.writeFileSync('descendant', String(c.pid)); c.unref();" + write(frame);
  const owner = own(child, begin, { cwd });
  assert.equal(await owner.run(), "unavailable");
  noPid(Number(await readFile(join(cwd, "descendant"), "utf8")));
  assert.deepEqual(results, [[new Uint8Array(), null]]);
});

test("abort reaps a same-group descendant holding the departed leader's stdout", async t => {
  const cwd = await scratch(t);
  const { results, begin } = capture();
  const child = "const fs = require('node:fs'); const c = require('node:child_process').spawn(" +
    "process.execPath, ['-e', 'setInterval(() => {}, 1000)'], {stdio: ['ignore', 1, 'ignore']});" +
    "fs.writeFileSync('pids', JSON.stringify([process.pid,c.pid])); c.unref();" + write(frame);
  const owner = own(child, begin, { cwd });
  const result = owner.run();
  const [leader, descendant] = JSON.parse(await eventually(
    () => readFile(join(cwd, "pids"), "utf8")));
  await eventually(() => {
    try { process.kill(leader, 0); } catch (error) { if (error.code === "ESRCH") return; throw error; }
    throw Object.assign(new Error(), { code: "ENOENT" });
  });
  assert.equal(await owner.cancel(), true);
  assert.equal(await result, "superseded");
  noPid(descendant);
  assert.deepEqual(results, []);
});
