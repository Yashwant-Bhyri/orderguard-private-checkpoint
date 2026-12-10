// Trusted host boot/read inputs for the explicit, signed local-paper held-review workflow.
import { createPrivateKey, createPublicKey } from "node:crypto";
import { closeSync, lstatSync, openSync, fstatSync, readFileSync, constants } from "node:fs";
import { dirname, resolve } from "node:path";

export function boundedFile(path, limit = 16384) {
  const fd = openSync(path, constants.O_RDONLY | constants.O_NONBLOCK | constants.O_NOFOLLOW);
  try {
    const info = fstatSync(fd);
    if (!info.isFile() || info.size <= 0 || info.size > limit) throw Error("Invalid paper host input.");
    const bytes = readFileSync(fd);
    if (bytes.length !== info.size) throw Error("Changing paper host input.");
    return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } finally { closeSync(fd); }
}

export function flatHostJson(text) {
  const value = JSON.parse(text);
  if (!value || typeof value !== "object" || Array.isArray(value) ||
      Object.values(value).some((s) => typeof s !== "string")) throw Error("Invalid paper host record.");
  // A flat string record has exactly one key token followed by a colon per entry.
  const tokens = [...text.matchAll(/"(?:[^"\\]|\\.)*"|:/g)].flatMap(([token], i, parts) =>
    parts[i + 1]?.[0] === ":" ? [JSON.parse(token)] : []);
  if (tokens.length !== Object.keys(value).length || new Set(tokens).size !== tokens.length) throw Error("Duplicate paper host field.");
  return value;
}

export function paperReviewHead(text) {
  const m = typeof text === "string" && /^([1-9][0-9]*):([a-f0-9]{64})$/.exec(text);
  if (!m || !Number.isSafeInteger(Number(m[1]))) throw Error("An exact paper head is required (SEQ:HASH).");
  return { seq: Number(m[1]), hash: m[2] };
}

function present(path) {
  try { lstatSync(path); return true; }
  catch (e) { if (e?.code === "ENOENT") return false; throw e; }
}

export function closedPaperLedger(path) {
  const info = lstatSync(path);
  if (!info.isFile() || info.isSymbolicLink() ||
      [".lock", "-wal", "-shm", "-journal"].some((suffix) => present(path + suffix))) {
    throw Error("Paper review reads require a closed checkpointed ledger without locks or sidecars.");
  }
  return info;
}

export function paperReviewBoot(file, ledger, pinnedOwnerPub) {
  const absolute = resolve(file);
  const config = flatHostJson(boundedFile(absolute));
  const { mode, tenantId, bookId, signingKeyFile, ledgerId, minimumHead } = config;
  const fields = ["mode", "tenantId", "bookId", "signingKeyFile"];
  if (mode === "resume") fields.push("ledgerId", "minimumHead");
  if ((mode !== "create" && mode !== "resume") || Object.keys(config).sort().join() !== fields.sort().join() ||
      !/^[A-Za-z0-9._:-]{1,128}$/.test(tenantId) || !/^[A-Za-z0-9._:-]{1,128}$/.test(bookId) || !signingKeyFile) {
    throw Error("Invalid paper review enrollment.");
  }
  const signingKey = createPrivateKey(boundedFile(resolve(dirname(absolute), signingKeyFile)));
  if (signingKey.asymmetricKeyType !== "ed25519" ||
      createPublicKey(signingKey).export({ format: "jwk" }).x === Buffer.from(pinnedOwnerPub, "base64").toString("base64url")) {
    throw Error("Paper review enrollment needs its own Ed25519 source key, distinct from the owner key.");
  }
  if (mode === "create") {
    if (["", ".lock", "-wal", "-shm", "-journal"].some((suffix) => present(ledger + suffix))) {
      throw Error("Paper create requires an unused ledger path.");
    }
    return { paperExecutionSourceV1: { mode, tenantId, bookId, signingKey }, paperHeldReviewV1: true };
  }
  if (!/^[a-f0-9]{32}$/.test(ledgerId)) throw Error("Invalid paper ledger generation.");
  closedPaperLedger(ledger);
  return { paperExecutionSourceV1: { mode, tenantId, bookId, signingKey, ledgerId }, paperHeldReviewV1: true,
    expectHead: paperReviewHead(minimumHead) };
}
