// Build disposable, truly signed stock paper inputs for the joined Memory experiment.
// Usage: sandboxed node stock_fixture.mjs --out NEW_DIRECTORY (only loopback is required).
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { createHash, generateKeyPairSync, sign, verify } from "node:crypto";
import { once } from "node:events";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { createInterface } from "node:readline";
import { DatabaseSync } from "node:sqlite";
import { startIngressMonitor } from "./stock_ingress.mjs";
import { fileURLToPath, pathToFileURL } from "node:url";

const repo = fileURLToPath(new URL("../../", import.meta.url));
const bridge = join(repo, "receiver/bridge/serve.mjs");
const ledgerTool = join(repo, "receiver/bridge/ledger-tool.mjs");
const digest = (bytes) => createHash("sha256").update(bytes).digest("hex");
const sidecars = (name) => [".lock", "-wal", "-shm", "-journal"].map((ending) => name + ending);
const WITHHELD = { status: "unavailable", identity: null, actionAuthority: false };
const terminal = (name, value) => writeFileSync(name, JSON.stringify(value), { mode: 0o600, flag: "wx" });
const proposal = (clientOrderId, quantity) => ({ symbol: "AAPL", side: "buy", quantity, limitPrice: 100, clientOrderId });
const targetOrder = proposal("fictional-review-target", 2);
const siblingOrder = proposal("fictional-review-sibling", 3);

function immutableState(ledger) {
  assert.ok(!sidecars(ledger).some(existsSync), "Expected a stopped, checkpointed paper ledger.");
  const ledgerSha256 = digest(readFileSync(ledger));
  const uri = pathToFileURL(ledger);
  uri.search = "mode=ro&immutable=1";
  const db = new DatabaseSync(uri.href, { readOnly: true, allowExtension: false });
  const freezeRows = (statement) => db.prepare(statement).all().map((row) => ({ ...row }));
  try {
    db.exec("PRAGMA query_only=ON; PRAGMA trusted_schema=OFF");
    const events = freezeRows("SELECT seq,type,order_id,prev_hash,hash,payload FROM events ORDER BY seq");
    const orders = freezeRows("SELECT seq,order_id,client_order_id,action_hash,symbol,side,quantity,limit_price,trusted_price,notional_cents,status,fill_price,day FROM orders ORDER BY seq");
    let hash = "0".repeat(64);
    for (const [index, e] of events.entries()) {
      assert.equal(e.seq, index + 1);
      assert.equal(e.prev_hash, hash);
      hash = digest([hash, e.seq, e.type, e.order_id ?? "", e.payload].join("|"));
      assert.equal(e.hash, hash);
    }
    const sum = (status) => orders.filter((o) => o.status === status).reduce((n, o) => n + o.notional_cents, 0);
    const meta = db.prepare("SELECT v FROM meta WHERE k=?");
    return {
      head: { seq: events.length, hash }, events,
      source: JSON.parse(meta.get("paper_execution_source_v1").v),
      preState: { heldNotionalCents: sum("held"), filledNotionalCents: sum("filled"), orders, ledgerSha256 },
    };
  } finally { db.close(); }
}

function expectedIdentity(state, configuredScope, input, submitted, pub) {
  const { events, head, preState } = state;
  assert.deepEqual(state.source, configuredScope);
  assert.equal(submitted.decision, "held");
  assert.equal(submitted.ledgerEffect, false);
  const orderId = "og_" + digest(configuredScope.mandateId + "|" + input.clientOrderId).slice(0, 16);
  assert.equal(submitted.orderId, orderId);
  const rows = preState.orders.filter((o) => o.client_order_id === input.clientOrderId);
  assert.equal(rows.length, 1);
  const row = rows[0];
  const actionHash = digest(JSON.stringify({ m: configuredScope.mandateId, symbol: input.symbol, side: input.side,
    quantity: input.quantity, limitPrice: input.limitPrice }));
  assert.equal(row.order_id, orderId);
  assert.equal(row.action_hash, actionHash);
  assert.equal(row.status, "held");
  assert.equal(row.notional_cents, input.quantity * input.limitPrice * 100);
  assert.equal(row.fill_price, null);
  const e = events[row.seq - 1];
  assert.equal(e.order_id, orderId);
  assert.equal(e.type, "held");
  const signed = JSON.parse(e.payload).paperHeldReviewV1;
  const reviewId = signed.body.reviewId;
  assert.match(reviewId, /^[0-9a-f]{32}$/);
  assert.equal(submitted.reviewId, reviewId);
  assert.deepEqual(signed.body, {
    type: "orderguard.local-paper.held-review.v1", scope: configuredScope, reviewId,
    order: { orderId, clientOrderId: input.clientOrderId, actionHash },
    held: { seq: e.seq, previousHash: e.prev_hash },
  });
  const s = configuredScope;
  const rawSignedBytes = Buffer.from(JSON.stringify([signed.body.type, s.tenantId, s.bookId, s.ledgerId, s.parentId, s.mandateId,
    s.sourceKeySha256, reviewId, orderId, input.clientOrderId, actionHash, e.seq, e.prev_hash]));
  assert.ok(verify(null, rawSignedBytes, pub, Buffer.from(signed.signature, "base64url")));
  return { scope: configuredScope, reviewId, orderId, clientOrderId: input.clientOrderId, actionHash,
    heldEvent: { seq: e.seq, hash: e.hash }, exactNativeHead: head };
}

export async function makeStockFixture(path, { ingress } = {}) {
  const out = resolve(path);
  mkdirSync(out, { mode: 0o700 }); // existence is an error; never use a caller's existing ledger
  const scratch = join(out, "disposable-runtime");
  mkdirSync(scratch, { mode: 0o700 });
  const childEnv = { PATH: process.env.PATH || "/usr/bin:/bin", TMPDIR: scratch, ORDERGUARD_DISABLE_LOCAL_ENV: "1" };
  const children = [];
  const owner = generateKeyPairSync("ed25519"), source = generateKeyPairSync("ed25519");
  const ownerPubFile = join(scratch, "owner.pub"), mandateFile = join(scratch, "mandate.json");
  const sourcePublicKey = join(out, "paper-source.pub"), sourceSecret = join(scratch, "paper-source.pem");
  writeFileSync(ownerPubFile, Buffer.from(owner.publicKey.export({ format: "jwk" }).x, "base64url").toString("base64"), { mode: 0o600 });
  writeFileSync(sourceSecret, source.privateKey.export({ format: "pem", type: "pkcs8" }), { mode: 0o600 });
  writeFileSync(sourcePublicKey, source.publicKey.export({ format: "pem", type: "spki" }), { mode: 0o600 });
  const sourceKeySha256 = digest(source.publicKey.export({ format: "der", type: "spki" }));
  // A shared synthetic expiry deliberately preserves the same deterministic
  // order ID across distinct cold fixtures; signer and ledger IDs stay fresh.
  const expiry = process.env.OG_JOINED_FIXTURE_EXPIRY ?? new Date(Date.now() + 900_000).toISOString();
  const delta = Date.parse(expiry) - Date.now();
  assert.ok(Number.isFinite(delta) && delta > 60_000 && delta < 3_600_000, "Invalid disposable fixture expiry.");
  const mandateBytes = Buffer.from(JSON.stringify({ symbols: ["AAPL"], sides: ["buy"], maxOrderNotionalUsd: 1000,
    maxDailyNotionalUsd: 2500, priceBandPct: 5, referencePrices: { AAPL: 100 },
    stepUpAboveUsd: 150, expiresAt: expiry }));
  terminal(mandateFile, { payload: mandateBytes.toString("base64"),
    signature: sign(null, mandateBytes, owner.privateKey).toString("base64") });
  const mandateId = digest(mandateBytes).slice(0, 16);
  const tenantId = "joined-paper-fictional";
  const stop = async (child) => {
    if (child.exitCode !== null || child.signalCode !== null) return;
    const stopped = once(child, "exit");
    const timer = setTimeout(() => child.kill("SIGKILL"), 8000);
    timer.unref();
    child.kill("SIGTERM");
    try { assert.equal((await stopped)[0], 0, "Stock Bridge did not close cleanly."); }
    finally { clearTimeout(timer); }
  };
  async function boot(ledger, name, bookId, mode = { mode: "create" }) {
    const configuration = join(scratch, name + ".json");
    terminal(configuration, { ...mode, tenantId, bookId, signingKeyFile: sourceSecret });
    const child = spawn(process.execPath, [bridge, "--mandate", mandateFile, "--pub", ownerPubFile,
      "--ledger", ledger, "--paper-review-source", configuration], { env: childEnv, stdio: ["ignore", "pipe", "ignore"] });
    children.push(child);
    const port = await new Promise((ok, bad) => {
      const lines = createInterface({ input: child.stdout });
      const timer = setTimeout(() => bad(new Error("Stock Bridge timed out.")), 25_000);
      lines.on("line", (line) => {
        const m = /^READY (\d+)$/.exec(line);
        if (m) { clearTimeout(timer); ok(Number(m[1])); }
      });
      child.once("exit", () => { clearTimeout(timer); bad(new Error("Stock Bridge exited before READY.")); });
      child.once("error", () => { clearTimeout(timer); bad(new Error("Stock Bridge did not launch.")); });
    });
    async function request(endpoint, value) {
      const options = value === undefined ? {} : { method: "POST",
        headers: { "content-type": "application/json" }, body: JSON.stringify(value) };
      const response = await fetch(`http://127.0.0.1:${port}${endpoint}`, { ...options, signal: AbortSignal.timeout(10000) });
      assert.ok(response.ok, "Stock paper entry failed.");
      return response.json();
    }
    return { child, port, request, stop: () => stop(child) };
  }
  async function writeBook(name, inputs) {
    const ledger = join(out, name + ".sqlite"), bookId = "fictional-" + name;
    const writer = await boot(ledger, name + "-create", bookId);
    const policy = await writer.request("/policy");
    assert.equal(policy.parentId, mandateId);
    assert.match(policy.ledgerId, /^[0-9a-f]{32}$/);
    const scope = { tenantId, bookId, ledgerId: policy.ledgerId, parentId: mandateId, mandateId, sourceKeySha256 };
    const scopeFile = join(out, name + "-scope.json");
    terminal(scopeFile, scope);
    const submitted = [];
    for (const input of inputs) {
      // The observed mode does not send proposals by any other route.
      submitted.push(ingress ? await ingress.submitSetup(name, writer.port, input) : await writer.request("/propose", input));
    }
    const before = await writer.request("/snapshot");
    assert.equal(before.orders.length, inputs.length);
    await writer.stop();
    const state = immutableState(ledger);
    const head = state.head;
    const exactHead = `${head.seq}:${head.hash}`;
    assert.equal(state.preState.heldNotionalCents, inputs.reduce((n, x) => n + x.quantity * x.limitPrice * 100, 0));
    assert.equal(state.preState.filledNotionalCents, 0);
    const identities = inputs.map((input, i) => expectedIdentity(state, scope, input, submitted[i], source.publicKey));
    const restarted = await boot(ledger, name + "-resume", bookId, { mode: "resume", ledgerId: scope.ledgerId, minimumHead: exactHead });
    assert.notEqual(writer.child.pid, restarted.child.pid);
    assert.deepEqual(await restarted.request("/snapshot"), before);
    await restarted.stop();
    const settled = immutableState(ledger);
    assert.deepEqual(settled.events, state.events);
    assert.deepEqual(settled.preState.orders, state.preState.orders);
    return identities.map((identity) => ({ ledger, scopeFile, sourcePublicKey, exactHead, identity, reviewId: identity.reviewId,
      orderId: identity.orderId, preState: settled.preState }));
  }
  function capture(book, independentExpected = book.identity, accepted = true) {
    const result = spawnSync(process.execPath, [ledgerTool, "read-held-review", "--ledger", book.ledger,
      "--review-id", book.reviewId, "--scope", book.scopeFile, "--source-pub", book.sourcePublicKey,
      "--expect-head", book.exactHead], { env: childEnv, stdio: ["ignore", "pipe", "ignore"], timeout: 10000 });
    assert.ifError(result.error);
    assert.equal(result.status, accepted ? 0 : 1);
    assert.ok(result.stdout.length > 0 && result.stdout.length <= 8192);
    const body = JSON.parse(result.stdout.toString("utf-8"));
    if (accepted) {
      assert.equal(body.status, "verified_historical_hold");
      assert.equal(body.actionAuthority, false);
      assert.deepEqual(body.identity, independentExpected);
    } else assert.deepEqual(body, WITHHELD);
    return { expected: independentExpected, exit_code: result.status, stdout_base64: result.stdout.toString("base64"),
      stdout_sha256: digest(result.stdout) };
  }
  try {
    const [target, sibling] = await writeBook("target", [targetOrder, siblingOrder]);
    const [foreign] = await writeBook("foreign", [targetOrder]);
    assert.equal(target.orderId, foreign.orderId, "The foreign control must really share the target order ID.");
    assert.equal(new Set([target.reviewId, sibling.reviewId, foreign.reviewId]).size, 3);
    const accepted = { A: capture(target), B: capture(foreign), C: capture(sibling) };
    const withheld = [
      { name: "same_order_foreign_review_request", ...capture({ ...foreign, reviewId: target.reviewId }, target.identity, false) },
      { name: "foreign_ledger_with_target_scope", ...capture({ ...foreign, scopeFile: target.scopeFile }, target.identity, false) },
      { name: "target_review_wrong_native_head", ...capture({ ...target, exactHead: foreign.exactHead }, target.identity, false) },
      { name: "target_review_old_ancestral_head", ...capture({ ...target,
        exactHead: `${target.identity.heldEvent.seq}:${target.identity.heldEvent.hash}` }, target.identity, false) },
    ];
    for (const book of [target, foreign]) assert.deepEqual(immutableState(book.ledger).preState, book.preState);
    return { schema: "og.joined.paper-stock-fixture/v1", books: { target, foreign, sibling }, capture: { accepted, withheld } };
  } finally {
    const stopped = await Promise.allSettled(children.map(stop));
    rmSync(scratch, { recursive: true, force: true });
    assert.ok(stopped.every((r) => r.status === "fulfilled"), "One stock process did not stop cleanly.");
  }
}

async function waitForIngressFinish() {
  const lines = createInterface({ input: process.stdin });
  let timer;
  try {
    const signal = await Promise.race([
      (async () => { for await (const line of lines) return line; return null; })(),
      new Promise((resolve) => { timer = setTimeout(() => resolve(null), 180_000); }),
    ]);
    assert.equal(signal, "finish", "Missing ingress read-window completion.");
  } finally { clearTimeout(timer); lines.close(); process.stdin.pause(); }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const observe = args.length === 3 && args[2] === "--observe-ingress";
  if ((!observe && args.length !== 2) || args[0] !== "--out" || !args[1]) {
    console.error("usage: stock_fixture.mjs --out NEW_DIRECTORY [--observe-ingress]"); process.exitCode = 2;
  } else {
    let ingress;
    try {
      if (observe) ingress = await startIngressMonitor();
      const manifest = await makeStockFixture(args[1], { ingress });
      if (ingress) manifest.ingress = ingress.beginRead();
      process.stdout.write(JSON.stringify(manifest) + "\n");
      if (ingress) {
        await waitForIngressFinish();
        process.stdout.write(JSON.stringify(ingress.receipt()) + "\n");
      }
    }
    catch (error) {
      console.error(error?.code === "EEXIST" ? "Output directory already exists." : "Stock fixture failed: " + (error?.name ?? "unknown"));
      process.exitCode = 1;
    } finally { if (ingress) await ingress.close(); }
  }
}
