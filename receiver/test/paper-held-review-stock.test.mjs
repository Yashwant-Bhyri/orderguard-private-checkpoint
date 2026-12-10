import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash, generateKeyPairSync, sign, verify } from "node:crypto";
import { once } from "node:events";
import { copyFileSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { spawn, spawnSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createInterface } from "node:readline";
import { DatabaseSync } from "node:sqlite";

const bridge = fileURLToPath(new URL("../bridge/serve.mjs", import.meta.url));
const ledgerTool = fileURLToPath(new URL("../bridge/ledger-tool.mjs", import.meta.url));
const digest = (b) => createHash("sha256").update(b).digest("hex");
const paper = { symbol: "AAPL", side: "buy", quantity: 2, limitPrice: 100, clientOrderId: "fictional-review-target" };
const noProof = { status: "unavailable", identity: null, actionAuthority: false };

function closedWitness(path) {
  const uri = pathToFileURL(path); uri.search = "mode=ro&immutable=1";
  const db = new DatabaseSync(uri.href, { readOnly: true });
  try {
    const events = db.prepare("SELECT seq,type,order_id,prev_hash,hash,payload FROM events ORDER BY seq").all();
    let prev = "0".repeat(64);
    for (const row of events) {
      assert.equal(row.prev_hash, prev);
      assert.equal(row.hash, digest([prev, row.seq, row.type, row.order_id ?? "", row.payload].join("|")));
      prev = row.hash;
    }
    return { head: `${events.length}:${prev}`, events,
      orders: db.prepare("SELECT order_id,client_order_id,action_hash,status,notional_cents,fill_price FROM orders ORDER BY seq").all() };
  } finally { db.close(); }
}

test("stock signed hold has durable scoped review identity and a strictly read-only exact-head lookup", { timeout: 60_000 }, async (t) => {
  const dir = mkdtempSync(join(tmpdir(), "og-held-review-stock-"));
  const children = [];
  t.after(async () => {
    for (const child of children) if (child.exitCode === null && !child.signalCode) {
      const gone = once(child, "exit"); child.kill("SIGTERM"); await gone;
    }
    rmSync(dir, { recursive: true, force: true });
  });
  const owner = generateKeyPairSync("ed25519"), source = generateKeyPairSync("ed25519");
  const ownerPub = join(dir, "owner.pub"), sourcePub = join(dir, "paper.pub"), sourceKey = join(dir, "paper.pem");
  writeFileSync(ownerPub, Buffer.from(owner.publicKey.export({ format: "jwk" }).x, "base64url").toString("base64"));
  writeFileSync(sourcePub, source.publicKey.export({ format: "pem", type: "spki" }));
  writeFileSync(sourceKey, source.privateKey.export({ format: "pem", type: "pkcs8" }), { mode: 0o600 });
  const foreignPub = join(dir, "foreign.pub");
  writeFileSync(foreignPub, generateKeyPairSync("ed25519").publicKey.export({ format: "pem", type: "spki" }));
  const mandate = join(dir, "mandate.json");
  const payload = Buffer.from(JSON.stringify({ symbols: ["AAPL"], sides: ["buy"], maxOrderNotionalUsd: 1000,
    maxDailyNotionalUsd: 2000, priceBandPct: 5, stepUpAboveUsd: 150, expiresAt: new Date(Date.now() + 900_000).toISOString(),
    referencePrices: { AAPL: 100 } }));
  writeFileSync(mandate, JSON.stringify({ payload: payload.toString("base64"), signature: sign(null, payload, owner.privateKey).toString("base64") }));
  const config = (label, bookId, extra = {}) => {
    const path = join(dir, label + ".json");
    writeFileSync(path, JSON.stringify({ mode: "create", tenantId: "fictional-tenant", bookId,
      signingKeyFile: "paper.pem", ...extra }));
    return path;
  };
  const args = (ledger, enrollment) => [bridge, "--mandate", mandate, "--pub", ownerPub,
    "--ledger", ledger, "--paper-review-source", enrollment];
  async function boot(ledger, enrollment) {
    const child = spawn(process.execPath, args(ledger, enrollment), { stdio: ["ignore", "pipe", "pipe"] });
    children.push(child);
    let err = "";
    child.stderr.on("data", (c) => { err += c; });
    const port = await new Promise((ok, bad) => {
      const lines = createInterface({ input: child.stdout });
      const timer = setTimeout(() => bad(Error("Bridge timeout: " + err)), 15000);
      lines.on("line", (line) => { const m = /^READY (\d+)$/.exec(line); if (m) { clearTimeout(timer); ok(m[1]); } });
      child.once("exit", () => { clearTimeout(timer); bad(Error("Bridge exited: " + err)); });
    });
    return {
      child, get: async (path) => (await fetch(`http://127.0.0.1:${port}${path}`)).json(),
      post: async (path, input) => (await fetch(`http://127.0.0.1:${port}${path}`, {
        method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(input),
      })).json(),
      stop: async () => { const gone = once(child, "exit"); child.kill("SIGTERM"); assert.equal((await gone)[0], 0); },
    };
  }
  const ledgerA = join(dir, "a.sqlite"), ledgerB = join(dir, "b.sqlite");
  const a = await boot(ledgerA, config("create-a", "fictional-book-a"));
  const aPolicy = await a.get("/policy");
  const created = await a.post("/propose", paper);
  assert.equal(created.decision, "held");
  assert.equal(created.ledgerEffect, false);
  assert.match(created.reviewId, /^[a-f0-9]{32}$/);
  assert.equal((await a.post("/propose", paper)).reviewId, created.reviewId);
  assert.equal((await a.post("/approve", { orderId: created.orderId })).decision, "denied");
  const beforeSnapshot = await a.get("/snapshot");
  assert.equal(beforeSnapshot.orders.length, 1);
  assert.equal(beforeSnapshot.orders[0].status, "held");
  assert.equal(beforeSnapshot.usedNotionalUsd, 200);
  await a.stop();

  const before = closedWitness(ledgerA);
  assert.equal(before.orders[0].notional_cents, 20000);
  assert.equal(before.orders[0].fill_price, null);
  const makeScope = (name, bookId, policy) => {
    const path = join(dir, name + ".json");
    writeFileSync(path, JSON.stringify({ tenantId: "fictional-tenant", bookId, ledgerId: policy.ledgerId,
      parentId: policy.parentId, mandateId: policy.parentId,
      sourceKeySha256: digest(source.publicKey.export({ format: "der", type: "spki" })) }));
    return path;
  };
  const scopeA = makeScope("scope-a", "fictional-book-a", aPolicy);
  const read = ({ ledger = ledgerA, id = created.reviewId, scope = scopeA, pub = sourcePub, head = before.head } = {}) => {
    const run = spawnSync(process.execPath, [ledgerTool, "read-held-review", "--ledger", ledger, "--review-id", id,
      "--scope", scope, "--source-pub", pub, "--expect-head", head], { encoding: "utf8", timeout: 10_000 });
    assert.equal(run.error, undefined, run.stderr);
    return [run.status, JSON.parse(run.stdout)];
  };
  const first = read();
  assert.equal(first[0], 0);
  const receipt = first[1];
  assert.equal(receipt.status, "verified_historical_hold");
  assert.equal(receipt.actionAuthority, false);
  assert.deepEqual(receipt.identity, {
    scope: JSON.parse(readFileSync(scopeA, "utf8")), reviewId: created.reviewId, orderId: created.orderId,
    clientOrderId: paper.clientOrderId, actionHash: before.orders[0].action_hash,
    heldEvent: { seq: before.events[0].seq, hash: before.events[0].hash },
    exactNativeHead: { seq: before.events[0].seq, hash: before.events[0].hash },
  });
  const s = receipt.identity.scope, e = before.events[0], o = before.orders[0];
  assert.equal(verify(null, Buffer.from(JSON.stringify(["orderguard.local-paper.held-review.v1",
    s.tenantId, s.bookId, s.ledgerId, s.parentId, s.mandateId, s.sourceKeySha256, created.reviewId,
    created.orderId, paper.clientOrderId, o.action_hash, e.seq, e.prev_hash])),
    source.publicKey, Buffer.from(receipt.signature, "base64url")), true);

  const old = join(dir, "old.sqlite"); copyFileSync(ledgerA, old);
  const signedResume = config("resume-a", "fictional-book-a", { mode: "resume", ledgerId: aPolicy.ledgerId, minimumHead: before.head });
  const resumed = await boot(ledgerA, signedResume);
  assert.notEqual(resumed.child.pid, a.child.pid);
  assert.deepEqual(await resumed.get("/snapshot"), beforeSnapshot);
  // The offline reader refuses the open writer; no order endpoint is called in the successful read journey.
  assert.deepEqual(read(), [1, noProof]);
  await resumed.stop();
  const preReadBytes = digest(readFileSync(ledgerA));
  assert.deepEqual(read(), first);
  assert.deepEqual(closedWitness(ledgerA), before);
  assert.equal(digest(readFileSync(ledgerA)), preReadBytes);

  const b = await boot(ledgerB, config("create-b", "fictional-book-b"));
  const bPolicy = await b.get("/policy"), foreign = await b.post("/propose", paper);
  assert.equal(foreign.orderId, created.orderId, "force same native order identifier");
  assert.notEqual(foreign.reviewId, created.reviewId);
  await b.stop();
  const other = closedWitness(ledgerB), scopeB = makeScope("scope-b", "fictional-book-b", bPolicy);
  assert.deepEqual(read({ ledger: ledgerB, head: other.head }), [1, noProof]);
  assert.deepEqual(read({ scope: scopeB }), [1, noProof]);
  assert.deepEqual(read({ pub: foreignPub }), [1, noProof]);
  assert.deepEqual(read({ head: "bad" }), [1, noProof]);
  assert.deepEqual(read({ id: foreign.reviewId }), [1, noProof]);

  // Force a higher frontier with an independent fixture action. The earlier head is known ancestry, not an exact match.
  const advance = await boot(ledgerA, signedResume);
  assert.equal((await advance.post("/propose", { ...paper, clientOrderId: "fictional-sibling" })).decision, "held");
  await advance.stop();
  const latest = closedWitness(ledgerA), aBytes = digest(readFileSync(ledgerA)), bBytes = digest(readFileSync(ledgerB));
  assert.deepEqual(read(), [1, noProof]);
  assert.deepEqual(read({ ledger: old, head: latest.head }), [1, noProof]);
  const atLatest = read({ head: latest.head });
  assert.equal(atLatest[0], 0);
  assert.equal(atLatest[1].identity.reviewId, created.reviewId);
  assert.deepEqual(atLatest[1].identity.heldEvent, receipt.identity.heldEvent);
  assert.equal(digest(readFileSync(ledgerA)), aBytes);
  assert.equal(digest(readFileSync(ledgerB)), bBytes);
  assert.equal(["-wal", "-shm", "-journal", ".lock"].some((suffix) => existsSync(ledgerA + suffix)), false);
});
