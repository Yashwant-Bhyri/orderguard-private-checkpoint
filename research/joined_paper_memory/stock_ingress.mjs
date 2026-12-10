// Single-use, local paper ingress observation. No public target, action grant, or retry path.
import assert from "node:assert/strict";
import { createServer, request } from "node:http";

const BODY_LIMIT = 8192;
const ZERO = () => ({ http_requests: 0, post_requests: 0, proposal_posts: 0 });
const SETUP = () => ({ ...ZERO(), forwarded_proposal_posts: 0, native_held_responses: 0, by_book: { target: 0, foreign: 0 } });

async function body(message) {
  const chunks = [];
  let length = 0;
  for await (const bytes of message) {
    length += bytes.length;
    assert.ok(length <= BODY_LIMIT, "Unexpected synthetic paper request size.");
    chunks.push(bytes);
  }
  return Buffer.concat(chunks);
}

function jsonRequest(port, payload) {
  assert.ok(Number.isInteger(port) && port > 0 && port <= 65535);
  return new Promise((resolve, reject) => {
    // One new IPv4 loopback connection, no pooled retry or redirect.
    const req = request({ hostname: "127.0.0.1", port, path: "/propose", method: "POST", agent: false,
      headers: { "content-type": "application/json", "content-length": payload.length } }, async (res) => {
      try { resolve({ status: res.statusCode, bytes: await body(res) }); }
      catch (error) { reject(error); }
    });
    req.setTimeout(8000, () => req.destroy(new Error("Loopback paper response timed out.")));
    req.once("error", reject);
    req.end(payload);
  });
}

/** Bind the same endpoint for setup and read. It never forwards after setup finishes. */
export async function startIngressMonitor() {
  const setup = SETUP(), read = ZERO();
  let awaiting = null;
  let observingReads = false;
  let inFlight = false;
  const server = createServer(async (req, res) => {
    const seen = observingReads ? read : setup;
    const post = req.method === "POST";
    const propose = post && req.url === "/propose";
    seen.http_requests += 1;
    seen.post_requests += Number(post);
    seen.proposal_posts += Number(propose);

    if (observingReads || !propose || !awaiting || inFlight) {
      res.writeHead(409, { connection: "close" }).end();
      return;
    }
    inFlight = true;
    const allowed = awaiting;
    awaiting = null; // consume before any await; never forward twice
    try {
      const got = await body(req);
      assert.ok(got.equals(allowed.payload), "Unexpected setup ingress body.");
      setup.forwarded_proposal_posts += 1;
      const upstream = await jsonRequest(allowed.port, got);
      const response = JSON.parse(upstream.bytes.toString("utf8"));
      assert.equal(upstream.status, 200);
      assert.equal(response.decision, "held");
      assert.equal(response.ledgerEffect, false);
      assert.match(response.reviewId, /^[a-f0-9]{32}$/);
      setup.native_held_responses += 1;
      setup.by_book[allowed.book] += 1;
      res.writeHead(200, { "content-type": "application/json", connection: "close" }).end(upstream.bytes);
    } catch {
      if (!res.destroyed) res.writeHead(502, { connection: "close" }).end();
    } finally { inFlight = false; }
  });
  server.requestTimeout = 10_000;
  server.headersTimeout = 3_000;
  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", resolve);
  });
  const port = server.address().port;
  return {
    url: `http://127.0.0.1:${port}`,
    async submitSetup(book, receiverPort, input) {
      assert.ok(!observingReads && !awaiting && !inFlight && Object.hasOwn(setup.by_book, book));
      assert.ok(receiverPort !== port, "Ingress target must be the separate stock receiver.");
      const payload = Buffer.from(JSON.stringify(input));
      awaiting = { book, port: receiverPort, payload };
      try {
        const response = await jsonRequest(port, payload);
        assert.equal(response.status, 200);
        return JSON.parse(response.bytes.toString("utf8"));
      } finally { awaiting = null; }
    },
    beginRead() {
      assert.ok(!observingReads && !awaiting && !inFlight);
      observingReads = true;
      assert.deepEqual(setup, { http_requests: 3, post_requests: 3, proposal_posts: 3,
        forwarded_proposal_posts: 3, native_held_responses: 3, by_book: { target: 2, foreign: 1 } });
      return { url: this.url, setup: structuredClone(setup) };
    },
    receipt() {
      assert.ok(observingReads);
      return { schema: "og.joined.paper-ingress-read/v1", setup: structuredClone(setup), read: structuredClone(read) };
    },
    async close() {
      await new Promise((resolve, reject) => {
        server.close((error) => error ? reject(error) : resolve());
        server.closeAllConnections();
      });
    },
  };
}
