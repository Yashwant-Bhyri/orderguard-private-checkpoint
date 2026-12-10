// Create a portable, synthetic stock held-event-at-head fixture. The closed
// ledger and all writer material stay in a disposable sender scratch directory.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { createHash, generateKeyPairSync, sign } from "node:crypto";
import { once } from "node:events";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import { createInterface } from "node:readline";
import { DatabaseSync } from "node:sqlite";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = fileURLToPath(import.meta.url);
const bridge = fileURLToPath(new URL("../../receiver/bridge/serve.mjs", import.meta.url));
const digest = (data) => createHash("sha256").update(data).digest("hex");
const write = (path, data) => writeFileSync(path, data, { mode: 0o600, flag: "wx" });
const data = (x) => Buffer.from(JSON.stringify(x) + "\n", "utf8");
const scopeKeys = ["tenantId", "bookId", "ledgerId", "parentId", "mandateId", "sourceKeySha256"];
const syntheticTarget = Object.freeze({ symbol: "AAPL", side: "buy", quantity: 2, limitPrice: 100,
  clientOrderId: "synthetic-recipient-held" });
const prefix = Object.freeze({ ...syntheticTarget, quantity: 1, clientOrderId: "synthetic-private-prefix-control" });
const SANDBOX = "/usr/bin/sandbox-exec";
const loopback = '(version 1) (allow default) (deny network-outbound) (allow network-outbound (remote ip "localhost:*"))';
const noNetwork = "(version 1) (allow default) (deny network*)";
const command = (profile) => process.platform === "darwin" && existsSync(SANDBOX)
  ? [SANDBOX, "-p", profile, process.execPath] : [process.execPath];
const hasNoSidecars = (path) => ![".lock", "-wal", "-shm", "-journal"].some((x) => existsSync(path + x));
function readDatabase(path) {
  assert.ok(hasNoSidecars(path));
  const uri = pathToFileURL(path);
  uri.search = "mode=ro&immutable=1";
  const db = new DatabaseSync(uri.href, { readOnly: true, allowExtension: false });
  db.exec("PRAGMA query_only=ON; PRAGMA trusted_schema=OFF");
  return db;
}

/** Observer gets native inputs, not the proposed sender packet. */
function witnessStock(path) {
  const { ledger, scope, order, observed } = JSON.parse(readFileSync(path, "utf8"));
  const db = readDatabase(ledger);
  try {
    assert.equal(Object.keys(scope).length, scopeKeys.length);
    const native = JSON.parse(db.prepare("SELECT v FROM meta WHERE k='paper_execution_source_v1'").get().v);
    for (const field of scopeKeys) assert.equal(native[field], scope[field]);
    const rows = db.prepare("SELECT seq,type,order_id,prev_hash,hash,payload FROM events ORDER BY seq").all();
    assert.deepEqual(rows.map((r) => r.type), ["filled", "held"]);
    let prev = "0".repeat(64);
    for (const [i, r] of rows.entries()) {
      assert.equal(r.seq, i + 1);
      assert.equal(r.prev_hash, prev);
      assert.equal(r.hash, digest([prev, r.seq, r.type, r.order_id, r.payload].join("|")));
      prev = r.hash;
    }
    const held = rows.at(-1);
    const actionHash = digest(JSON.stringify({ m: scope.mandateId, symbol: order.symbol, side: order.side,
      quantity: order.quantity, limitPrice: order.limitPrice }));
    const orderId = "og_" + digest(scope.mandateId + "|" + order.clientOrderId).slice(0, 16);
    const row = db.prepare("SELECT * FROM orders WHERE seq=?").get(held.seq);
    const receipt = JSON.parse(held.payload).paperHeldReviewV1.body;
    assert.equal(observed.orderId, orderId);
    assert.equal(observed.reviewId, receipt.reviewId);
    assert.equal(held.order_id, orderId);
    assert.equal(row.order_id, orderId);
    assert.equal(row.action_hash, actionHash);
    assert.equal(row.client_order_id, order.clientOrderId);
    assert.equal(row.status, "held");
    assert.equal(row.notional_cents, 20_000);
    assert.equal(row.fill_price, null);
    assert.equal(receipt.order.actionHash, actionHash);
    return { schema: "og.paper-recipient-held-expectation/v1", scope, exactHead: { seq: held.seq, hash: held.hash },
      reviewId: observed.reviewId, orderId, clientOrderId: order.clientOrderId, actionHash };
  } finally { db.close(); }
}

/** Sender exports one exact preimage and linkage, with no statement that verification passed. */
function rawHeldAtHead(ledger, targetOrderId) {
  const db = readDatabase(ledger);
  try {
    const r = db.prepare("SELECT seq,type,order_id,prev_hash,hash,payload FROM events ORDER BY seq DESC LIMIT 1").get();
    assert.equal(r.type, "held");
    assert.equal(r.order_id, targetOrderId);
    return { schema: "og.paper-recipient-held-bundle/v1", event: { seq: r.seq, type: r.type, orderId: r.order_id,
      previousHash: r.prev_hash, payloadBase64: Buffer.from(r.payload, "utf8").toString("base64"), hash: r.hash } };
  } finally { db.close(); }
}

export async function produce(outDir) {
  const out = resolve(outDir);
  mkdirSync(out, { mode: 0o700 }); // No reuse of an operator directory or ledger.
  const scratch = join(out, "discarded-sender");
  mkdirSync(scratch, { mode: 0o700 });
  const env = { HOME: scratch, TMPDIR: scratch, PATH: process.env.PATH || "/usr/bin:/bin", ORDERGUARD_DISABLE_LOCAL_ENV: "1" };
  let writer;
  let closed;
  async function stop() {
    if (!writer || writer.exitCode !== null || writer.signalCode !== null) return;
    const timer = setTimeout(() => writer.kill("SIGKILL"), 8000);
    timer.unref();
    writer.kill("SIGTERM");
    try { assert.equal((await closed)[0], 0); }
    finally { clearTimeout(timer); }
  }
  try {
    const owner = generateKeyPairSync("ed25519"), source = generateKeyPairSync("ed25519");
    const ownerPub = join(scratch, "owner.pub"), signingKeyFile = join(scratch, "signing.pem");
    const ledger = join(scratch, "synthetic.sqlite"), mandate = join(scratch, "mandate.json");
    const enrollment = join(scratch, "source.json");
    const publicPem = source.publicKey.export({ format: "pem", type: "spki" });
    write(ownerPub, Buffer.from(owner.publicKey.export({ format: "jwk" }).x, "base64url").toString("base64"));
    write(signingKeyFile, source.privateKey.export({ format: "pem", type: "pkcs8" }));
    const expiry = process.env.OG_RECIPIENT_FIXTURE_EXPIRY ?? new Date(Date.now() + 900_000).toISOString();
    assert.ok(Date.parse(expiry) - Date.now() > 60_000 && Date.parse(expiry) - Date.now() < 3_600_000);
    const payload = Buffer.from(JSON.stringify({ symbols: ["AAPL"], sides: ["buy"], maxOrderNotionalUsd: 1000,
      maxDailyNotionalUsd: 2000, priceBandPct: 5, stepUpAboveUsd: 150, referencePrices: { AAPL: 100 }, expiresAt: expiry }));
    const mandateId = digest(payload).slice(0, 16);
    write(mandate, data({ payload: payload.toString("base64"), signature: sign(null, payload, owner.privateKey).toString("base64") }));
    const tenantId = "synthetic-recipient-tenant", bookId = "synthetic-recipient-book";
    write(enrollment, data({ mode: "create", tenantId, bookId, signingKeyFile }));
    const [exe, ...sandboxArgs] = command(loopback);
    writer = spawn(exe, [...sandboxArgs, bridge, "--mandate", mandate, "--pub", ownerPub,
      "--ledger", ledger, "--paper-review-source", enrollment], { cwd: scratch, env, stdio: ["ignore", "pipe", "ignore"] });
    closed = once(writer, "exit");
    // Spawn errors are also observed below, including before a usable exit listener.
    closed.catch(() => {});
    const port = await new Promise((ok, bad) => {
      const lines = createInterface({ input: writer.stdout });
      const timeout = setTimeout(() => bad(Error("Stock recipient fixture unavailable.")), 20000);
      lines.on("line", (line) => {
        const m = /^READY (\d+)$/.exec(line);
        if (m) { clearTimeout(timeout); ok(Number(m[1])); }
      });
      writer.once("error", () => { clearTimeout(timeout); bad(Error("Stock recipient fixture did not start.")); });
      writer.once("exit", () => { clearTimeout(timeout); bad(Error("Stock recipient fixture exited.")); });
    });
    const call = async (path, value) => {
      const response = await fetch(`http://127.0.0.1:${port}${path}`, { signal: AbortSignal.timeout(8000),
        ...(value === undefined ? {} : { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(value) }) });
      assert.ok(response.ok);
      return response.json();
    };
    const policy = await call("/policy");
    assert.equal(policy.parentId, mandateId);
    assert.match(policy.ledgerId, /^[a-f0-9]{32}$/);
    const unrelated = await call("/propose", prefix);
    assert.equal(unrelated.decision, "filled");
    const held = await call("/propose", syntheticTarget);
    assert.equal(held.decision, "held");
    assert.equal(held.ledgerEffect, false);
    assert.match(held.reviewId, /^[a-f0-9]{32}$/);
    await stop();
    const preRead = digest(readFileSync(ledger));
    const scope = { tenantId, bookId, ledgerId: policy.ledgerId, parentId: mandateId, mandateId,
      sourceKeySha256: digest(source.publicKey.export({ format: "der", type: "spki" })) };
    const localObservation = join(scratch, "observer-input.json");
    write(localObservation, data({ ledger, scope, order: syntheticTarget, observed: { reviewId: held.reviewId, orderId: held.orderId } }));
    const [observer, ...observerArgs] = command(noNetwork);
    const observation = spawnSync(observer, [...observerArgs, here, "--fixture-witness", localObservation],
      { cwd: scratch, env, stdio: ["ignore", "pipe", "ignore"], timeout: 10000, maxBuffer: 16384 });
    assert.ifError(observation.error);
    assert.equal(observation.status, 0);
    const expected = JSON.parse(observation.stdout.toString("utf8"));
    const packed = rawHeldAtHead(ledger, held.orderId);
    assert.equal(packed.event.seq, expected.exactHead.seq);
    assert.equal(packed.event.hash, expected.exactHead.hash);
    assert.equal(digest(readFileSync(ledger)), preRead);
    assert.ok(hasNoSidecars(ledger));
    const handoff = join(out, "handoff"), custody = join(out, "witness");
    mkdirSync(handoff, { mode: 0o700 });
    mkdirSync(custody, { mode: 0o700 });
    const bundle = join(handoff, "bundle.json"), sourcePublicKey = join(handoff, "source-public.pem");
    const expectation = join(custody, "expectation.json");
    write(bundle, data(packed));
    write(sourcePublicKey, publicPem);
    write(expectation, observation.stdout);
    return { schema: "og.paper-recipient-fixture/v1", bundle: relative(out, bundle),
      sourcePublicKey: relative(out, sourcePublicKey), expectation: relative(out, expectation),
      expectationSha256: digest(observation.stdout) };
  } finally {
    try { await stop(); }
    finally { rmSync(scratch, { recursive: true, force: true }); }
  }
}

if (process.argv[1] && resolve(process.argv[1]) === here) {
  const args = process.argv.slice(2);
  try {
    if (args.length !== 2 || !args[1]) throw Error("expected fixture arguments");
    let result;
    if (args[0] === "--out") result = await produce(args[1]);
    else if (args[0] === "--fixture-witness") result = witnessStock(args[1]);
    else throw Error("unknown fixture operation");
    process.stdout.write(data(result));
  } catch (error) {
    // Sender CLI output does not expose native paths or credentials.
    console.error(error?.code === "EEXIST" ? "Output directory already exists." : "Stock occurrence fixture unavailable.");
    process.exitCode = 1;
  }
}
