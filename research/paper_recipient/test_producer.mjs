// Producer-side checks; independent clean recipient verification has its own tests.
import assert from "node:assert/strict";
import { createHash, createPublicKey, verify } from "node:crypto";
import { mkdtempSync, readdirSync, readFileSync, rmSync } from "node:fs";
import { spawn } from "node:child_process";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const script = fileURLToPath(new URL("./producer.mjs", import.meta.url));
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");

function run(cwd, folder, expiry) {
  return new Promise((ok, bad) => {
    const child = spawn(process.execPath, ["--no-warnings", script, "--out", join(cwd, folder)], {
      cwd, env: { PATH: process.env.PATH, HOME: cwd, TMPDIR: cwd, OG_RECIPIENT_FIXTURE_EXPIRY: expiry },
      stdio: ["ignore", "pipe", "pipe"],
    });
    const timer = setTimeout(() => child.kill("SIGTERM"), 25_000);
    const stdout = [];
    let stderr = "";
    child.stdout.on("data", (bytes) => stdout.push(bytes));
    child.stderr.on("data", (bytes) => { stderr += bytes; });
    child.once("error", (error) => { clearTimeout(timer); bad(error); });
    child.once("close", (code) => {
      clearTimeout(timer);
      ok({ code, stderr, stdout: Buffer.concat(stdout) });
    });
  });
}

function independentlyRead(dir, result) {
  assert.equal(result.code, 0, result.stderr);
  const output = JSON.parse(result.stdout);
  assert.deepEqual(output, {
    schema: "og.paper-recipient-fixture/v1", bundle: "handoff/bundle.json", sourcePublicKey: "handoff/source-public.pem",
    expectation: "witness/expectation.json", expectationSha256: output.expectationSha256,
  });
  assert.deepEqual(readdirSync(dir).sort(), ["handoff", "witness"]);
  assert.deepEqual(readdirSync(join(dir, "handoff")).sort(), ["bundle.json", "source-public.pem"]);
  assert.deepEqual(readdirSync(join(dir, "witness")), ["expectation.json"]);
  const raw = readFileSync(join(dir, output.bundle));
  const pin = readFileSync(join(dir, output.expectation));
  const pem = readFileSync(join(dir, output.sourcePublicKey), "utf8");
  assert.equal(sha(pin), output.expectationSha256);
  assert.match(pem, /^-----BEGIN PUBLIC KEY-----/);
  assert.doesNotMatch(pem, /PRIVATE KEY/);
  const packet = JSON.parse(raw), expected = JSON.parse(pin);
  assert.deepEqual(Object.keys(packet).sort(), ["event", "schema"]);
  assert.deepEqual(Object.keys(packet.event).sort(), ["hash", "orderId", "payloadBase64", "previousHash", "seq", "type"]);
  const event = packet.event;
  const payload = Buffer.from(event.payloadBase64, "base64").toString("utf8");
  assert.doesNotMatch(payload, /synthetic-private-prefix-control|paperExecutionOriginalV1|grants_authority|verified_historical/);
  assert.equal(event.seq, 2);
  assert.equal(event.type, "held");
  assert.notEqual(event.previousHash, "0".repeat(64));
  assert.equal(sha([event.previousHash, event.seq, event.type, event.orderId, payload].join("|")), expected.exactHead.hash);
  assert.equal(event.hash, expected.exactHead.hash);
  const held = JSON.parse(payload).paperHeldReviewV1;
  const s = expected.scope;
  const key = createPublicKey(pem);
  assert.equal(sha(key.export({ type: "spki", format: "der" })), s.sourceKeySha256);
  assert.equal(held.body.reviewId, expected.reviewId);
  assert.deepEqual(held.body.scope, s);
  const canonical = JSON.stringify([held.body.type, s.tenantId, s.bookId, s.ledgerId, s.parentId, s.mandateId,
    s.sourceKeySha256, expected.reviewId, expected.orderId, expected.clientOrderId, expected.actionHash,
    event.seq, event.previousHash]);
  assert.equal(verify(null, Buffer.from(canonical), key, Buffer.from(held.signature, "base64url")), true);
  return { expected, packet };
}

test("two genuine producers transport only one head event, never source state or prior rows", { timeout: 60_000 }, async (t) => {
  const root = mkdtempSync(join(tmpdir(), "og-paper-recipient-producers-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const expiry = new Date(Date.now() + 900_000).toISOString();
  const [a, f] = await Promise.all([run(root, "target", expiry), run(root, "foreign", expiry)]);
  const one = independentlyRead(join(root, "target"), a), two = independentlyRead(join(root, "foreign"), f);
  assert.equal(one.expected.orderId, two.expected.orderId);
  assert.equal(one.expected.actionHash, two.expected.actionHash);
  assert.equal(one.expected.scope.bookId, two.expected.scope.bookId);
  assert.notEqual(one.expected.scope.ledgerId, two.expected.scope.ledgerId);
  assert.notEqual(one.expected.scope.sourceKeySha256, two.expected.scope.sourceKeySha256);
  assert.notEqual(one.expected.exactHead.hash, two.expected.exactHead.hash);
  const retry = await run(root, "target", expiry);
  assert.equal(retry.code, 1);
  assert.equal(retry.stdout.length, 0);
  assert.match(retry.stderr, /already exists/);
  independentlyRead(join(root, "target"), a);
});
