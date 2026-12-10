import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { createHash, generateKeyPairSync, sign } from "node:crypto";
import { once } from "node:events";
import { copyFileSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createInterface } from "node:readline";
import { test } from "node:test";
import { DatabaseSync } from "node:sqlite";
import { fileURLToPath, pathToFileURL } from "node:url";

const checker = fileURLToPath(new URL("./check.mjs", import.meta.url));
const bridge = fileURLToPath(new URL("../../receiver/bridge/serve.mjs", import.meta.url));
const sha = (b) => createHash("sha256").update(b).digest("hex");
const physical = (path) => sha(readFileSync(path));
const SANDBOX = "/usr/bin/sandbox-exec";
const strictNetwork = process.platform === "darwin" && existsSync(SANDBOX);
const envFor = (profile) => strictNetwork ? [SANDBOX, "-p", profile, process.execPath] : [process.execPath];
const setupCommand = envFor('(version 1) (allow default) (deny network-outbound) (allow network-outbound (remote ip "localhost:*"))');
const readCommand = envFor("(version 1) (allow default) (deny network*)");
const use = (o) => ({ current_freshness: "not_established", original_outcomes: "not_assessed",
  authorizes_retry: false, authorizes_release: false, starts_writer: false, ...o });

function independentlyObserve(path) {
  const uri = pathToFileURL(path);
  uri.search = "mode=ro&immutable=1";
  const db = new DatabaseSync(uri.href, { readOnly: true, allowExtension: false });
  try {
    const chain = db.prepare("SELECT * FROM events ORDER BY seq").all();
    let prev = "0".repeat(64);
    const heads = chain.map((r, i) => {
      assert.equal(r.seq, i + 1);
      assert.equal(r.prev_hash, prev);
      prev = sha([prev, r.seq, r.type, r.order_id ?? "", r.payload].join("|"));
      assert.equal(prev, r.hash);
      return `${r.seq}:${prev}`;
    });
    assert.ok(heads.length);
    const counts = db.prepare("SELECT status,count(*) AS count FROM orders GROUP BY status ORDER BY status").all()
      .map((r) => [r.status, Number(r.count)]);
    return { head: heads.at(-1), heads, sha: physical(path), counts };
  } finally { db.close(); }
}

test("real stopped paper images, exact independent witness, no outcome inference", { timeout: 65000 }, async (t) => {
  const root = mkdtempSync(join(tmpdir(), "og-paper-restore-witness-"));
  const children = [];
  t.after(async () => {
    for (const child of children) {
      if (child.exitCode !== null || child.signalCode !== null) continue;
      const finished = once(child, "exit");
      child.kill("SIGTERM");
      await finished;
    }
    rmSync(root, { recursive: true, force: true });
  });
  const write = (name, content) => {
    const path = join(root, name);
    writeFileSync(path, content, { mode: 0o600 });
    return path;
  };
  const owner = generateKeyPairSync("ed25519"), source = generateKeyPairSync("ed25519");
  const pinnedOwner = write("owner.pub", Buffer.from(owner.publicKey.export({ format: "jwk" }).x, "base64url").toString("base64"));
  const publicSource = write("source.pub", source.publicKey.export({ format: "pem", type: "spki" }));
  const secret = write("source.pem", source.privateKey.export({ format: "pem", type: "pkcs8" }));
  const payload = Buffer.from(JSON.stringify({ symbols: ["AAPL"], sides: ["buy"], maxOrderNotionalUsd: 1000,
    maxDailyNotionalUsd: 3000, priceBandPct: 5, stepUpAboveUsd: 150, referencePrices: { AAPL: 100 },
    expiresAt: new Date(Date.now() + 900_000).toISOString() }));
  const mandate = write("mandate.json", JSON.stringify({ payload: payload.toString("base64"),
    signature: sign(null, payload, owner.privateKey).toString("base64") }));
  const m = sha(payload).slice(0, 16);
  const tenantId = "paper-fixture", bookId = "paper-book-repeated-label";
  const env = { TMPDIR: root, HOME: root, PATH: process.env.PATH, ORDERGUARD_DISABLE_LOCAL_ENV: "1" };
  async function boot(ledger, name, mode = { mode: "create" }) {
    const cfg = write(name + ".json", JSON.stringify({ ...mode, tenantId, bookId, signingKeyFile: secret }));
    const child = spawn(setupCommand[0], [...setupCommand.slice(1), bridge, "--mandate", mandate, "--pub", pinnedOwner, "--ledger", ledger,
      "--paper-review-source", cfg], { cwd: root, env, stdio: ["ignore", "pipe", "ignore"] });
    children.push(child);
    const port = await new Promise((ok, bad) => {
      const lines = createInterface({ input: child.stdout });
      const timer = setTimeout(() => bad(Error("No paper Bridge READY")), 20000);
      lines.on("line", (s) => { if (/^READY \d+$/.test(s)) { clearTimeout(timer); ok(Number(s.slice(6))); } });
      child.once("exit", () => { clearTimeout(timer); bad(Error("Paper Bridge exited")); });
      child.once("error", () => { clearTimeout(timer); bad(Error("Paper Bridge failed")); });
    });
    const call = async (path, body) => {
      const response = await fetch(`http://127.0.0.1:${port}${path}`, { signal: AbortSignal.timeout(5000),
        ...(body ? { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) } : {}) });
      assert.equal(response.status, 200);
      return response.json();
    };
    return {
      pid: child.pid, call,
      async stop() {
        const finished = once(child, "exit");
        child.kill("SIGTERM");
        assert.equal((await finished)[0], 0);
      },
    };
  }
  const active = join(root, "active.sqlite"), earlier = join(root, "retained-old.sqlite"), foreign = join(root, "foreign.sqlite");
  const action = (clientOrderId, quantity) => ({ clientOrderId, quantity, symbol: "AAPL", side: "buy", limitPrice: 100 });
  const a = await boot(active, "create");
  const policy = await a.call("/policy");
  assert.equal(policy.parentId, m);
  const held = await a.call("/propose", action("synthetic-held-anchor", 2));
  assert.equal(held.decision, "held");
  await a.stop();
  const scratchHead = independentlyObserve(active);
  assert.deepEqual(scratchHead.counts, [["held", 1]]);
  copyFileSync(active, earlier);
  const prior = independentlyObserve(earlier);
  assert.deepEqual(prior, scratchHead);
  // Restart only the unadvanced active writer. The retained old file never runs a writer.
  const b = await boot(active, "resume-active", { mode: "resume", ledgerId: policy.ledgerId, minimumHead: prior.head });
  assert.notEqual(a.pid, b.pid);
  assert.equal((await b.call("/propose", action("synthetic-independent-paper-fill", 1))).decision, "filled");
  await b.stop();
  const later = independentlyObserve(active);
  assert.deepEqual(later.counts, [["filled", 1], ["held", 1]]);
  assert.equal(later.heads[0], prior.head);

  const f = await boot(foreign, "create-foreign");
  const foreignPolicy = await f.call("/policy");
  const sameOrder = await f.call("/propose", action("synthetic-held-anchor", 2));
  assert.equal(sameOrder.orderId, held.orderId);
  assert.notEqual(foreignPolicy.ledgerId, policy.ledgerId);
  await f.stop();
  const independent = independentlyObserve(foreign);
  const edited = join(root, "date-only-edited.sqlite");
  copyFileSync(earlier, edited);
  const db = new DatabaseSync(edited);
  db.exec("UPDATE orders SET day='2000-01-01'");
  db.close();
  assert.equal(independentlyObserve(edited).head, prior.head);
  assert.notEqual(physical(edited), prior.sha);

  const manifestCore = {
    schema: "og.paper.restore-image-witness/v1", tenantId, bookId, ledgerId: policy.ledgerId,
    parentId: m, mandateId: m, sourceKeySha256: sha(source.publicKey.export({ format: "der", type: "spki" })),
    anchorReviewId: held.reviewId,
    candidateImageSha256: prior.sha, candidateHead: prior.head, retainedImageSha256: later.sha, retainedHead: later.head,
  };
  const put = (name, changes) => {
    const content = JSON.stringify({ ...manifestCore, ...changes });
    return { manifest: write(name + ".json", content), pin: sha(content) };
  };
  const selected = put("proper-witness", {});
  const observe = ({ candidate = earlier, retained = active, witness = selected, sourcePub = publicSource } = {}) => {
    const result = spawnSync(readCommand[0], [...readCommand.slice(1), checker, "--candidate", candidate, "--retained", retained,
      "--manifest", witness.manifest, "--manifest-sha256", witness.pin, "--source-pub", sourcePub],
      { cwd: root, env, encoding: "utf8", timeout: 10000 });
    assert.ifError(result.error);
    assert.ok(result.stdout, result.stderr);
    return [result.status, JSON.parse(result.stdout)];
  };
  const noProof = [3, use({ status: "unavailable" })];

  await t.test("strict ancestor identifies behind, independently retained cut only", () => {
    assert.deepEqual(observe(), [0, use({ status: "behind", candidate_known_seq: 1, independently_retained_seq: 2 })]);
  });
  await t.test("byte-exact matching retained cut is not current", () => {
    const match = put("equal-witness", { candidateImageSha256: later.sha, candidateHead: later.head });
    assert.deepEqual(observe({ candidate: active, witness: match }),
      [0, use({ status: "matches_witnessed_cut", candidate_known_seq: 2, independently_retained_seq: 2 })]);
  });
  await t.test("missing/mismatched witness and same-head altered bytes are unavailable", () => {
    const noArgs = spawnSync(readCommand[0], [...readCommand.slice(1), checker], { cwd: root, env, encoding: "utf8", timeout: 10000 });
    assert.deepEqual([noArgs.status, JSON.parse(noArgs.stdout)], noProof);
    assert.deepEqual(observe({ retained: join(root, "missing.sqlite") }), noProof);
    assert.deepEqual(observe({ witness: { ...selected, pin: "a".repeat(64) } }), noProof);
    assert.deepEqual(observe({ candidate: edited }), noProof);
  });
  await t.test("foreign generation remains unavailable with matching labels and order ID", () => {
    const swap = put("foreign-pins", { retainedImageSha256: independent.sha, retainedHead: independent.head });
    assert.deepEqual(observe({ retained: foreign, witness: swap }), noProof);
    assert.deepEqual(observe({ sourcePub: write("wrong.pub", owner.publicKey.export({ type: "spki", format: "pem" })) }), noProof);
  });
  await t.test("reversing the independent witness or presenting a lock does not prove behind", () => {
    const reverse = put("reverse-pins", { candidateImageSha256: later.sha, candidateHead: later.head,
      retainedImageSha256: prior.sha, retainedHead: prior.head });
    assert.deepEqual(observe({ candidate: active, retained: earlier, witness: reverse }), noProof);
    const copy = join(root, "operator-copy.sqlite"); copyFileSync(earlier, copy);
    write("operator-copy.sqlite.lock", "never-start");
    assert.deepEqual(observe({ candidate: copy }), noProof);
    assert.ok(existsSync(copy + ".lock"));
  });
  for (const [file, before] of [[earlier, prior], [active, later], [foreign, independent]]) {
    assert.deepEqual(independentlyObserve(file), before);
    assert.ok(![".lock", "-wal", "-shm", "-journal"].some((suffix) => existsSync(file + suffix)));
  }
});
