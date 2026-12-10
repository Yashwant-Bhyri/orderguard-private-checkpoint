// Offline research observer. Compare two exact stopped stock paper images, never a running writer.
import { createHash, createPublicKey } from "node:crypto";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { DatabaseSync } from "node:sqlite";
import { fileURLToPath, pathToFileURL } from "node:url";
import { register } from "tsx/esm/api";
import { boundedFile, closedPaperLedger, flatHostJson, paperReviewHead } from "../../receiver/bridge/paper-review-source.mjs";

register();
const { parseHeldReviewScope, readHeldReview } = await import("../../receiver/core/paper-held-review.ts");
const SCHEMA = "og.paper.restore-image-witness/v1";
const HEX = /^[a-f0-9]{64}$/;
const OPAQUE = /^[a-f0-9]{32}$/;
const LIMIT = 32 * 1024 * 1024; // Bounded local experiment, not a production image reader.
const digest = (bytes) => createHash("sha256").update(bytes).digest("hex");
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const known = { current_freshness: "not_established", original_outcomes: "not_assessed",
  authorizes_retry: false, authorizes_release: false, starts_writer: false };

function requireProof(ok) {
  if (!ok) throw new Error("Pinned paper witness did not verify.");
}

function expected(path, pin) {
  requireProof(HEX.test(pin));
  const raw = boundedFile(path);
  requireProof(digest(raw) === pin);
  const manifest = flatHostJson(raw);
  const { schema, tenantId, bookId, ledgerId, parentId, mandateId, sourceKeySha256,
    anchorReviewId, candidateImageSha256, candidateHead, retainedImageSha256, retainedHead } = manifest;
  requireProof(Object.keys(manifest).length === 12 && schema === SCHEMA && OPAQUE.test(anchorReviewId) &&
    HEX.test(candidateImageSha256) && HEX.test(retainedImageSha256));
  return { scope: parseHeldReviewScope({ tenantId, bookId, ledgerId, parentId, mandateId, sourceKeySha256 }),
    anchorReviewId, candidate: { sha: candidateImageSha256, head: paperReviewHead(candidateHead) },
    retained: { sha: retainedImageSha256, head: paperReviewHead(retainedHead) } };
}

function image(path, pinned, scope, key, reviewId, earlierHead = null) {
  const absolute = resolve(path);
  const verifyFile = () => {
    const stat = closedPaperLedger(absolute);
    requireProof(stat.size > 0 && stat.size <= LIMIT && digest(readFileSync(absolute)) === pinned.sha);
    return [stat.dev, stat.ino, stat.size, stat.mtimeMs, stat.ctimeMs];
  };
  const before = verifyFile();
  const uri = pathToFileURL(absolute);
  uri.search = "mode=ro&immutable=1";
  const db = new DatabaseSync(uri.href, { readOnly: true, allowExtension: false });
  try {
    db.exec("PRAGMA query_only=ON; PRAGMA trusted_schema=OFF");
    const result = readHeldReview(db, { scope, trustedPublicKey: key, exactHead: pinned.head, reviewId });
    requireProof(result.status === "verified_historical_hold" && result.actionAuthority === false);
    const atEarlier = earlierHead &&
      db.prepare("SELECT hash FROM events WHERE seq=?").get(earlierHead.seq)?.hash;
    requireProof(!earlierHead || atEarlier === earlierHead.hash);
    const { exactNativeHead, ...anchor } = result.identity;
    return { anchor, head: exactNativeHead };
  } finally {
    db.close();
    requireProof(same(verifyFile(), before));
  }
}

/** Trusted external pins are mandatory. No trust is sourced from the selected SQLite file or its labels. */
export function classify({ candidate, retained, manifest, manifestSha256, sourcePub } = {}) {
  const blocked = { status: "unavailable", ...known };
  try {
    requireProof([candidate, retained, manifest, manifestSha256, sourcePub].every((s) => typeof s === "string" && s.length > 0));
    const p = expected(manifest, manifestSha256), pub = createPublicKey(boundedFile(sourcePub));
    const c = image(candidate, p.candidate, p.scope, pub, p.anchorReviewId);
    const r = image(retained, p.retained, p.scope, pub, p.anchorReviewId, c.head);
    requireProof(same(c.anchor, r.anchor));
    if (c.head.seq < r.head.seq) {
      return { status: "behind", candidate_known_seq: c.head.seq, independently_retained_seq: r.head.seq, ...known };
    }
    requireProof(same(c.head, r.head) && p.candidate.sha === p.retained.sha);
    return { status: "matches_witnessed_cut", candidate_known_seq: c.head.seq, independently_retained_seq: r.head.seq, ...known };
  } catch { return blocked; }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const map = new Map([["--candidate", "candidate"], ["--retained", "retained"], ["--manifest", "manifest"],
    ["--manifest-sha256", "manifestSha256"], ["--source-pub", "sourcePub"]]);
  const opts = {};
  const args = process.argv.slice(2);
  let valid = args.length % 2 === 0;
  for (let i = 0; i < args.length; i += 2) {
    const name = map.get(args[i]);
    if (!name || name in opts) valid = false;
    else opts[name] = args[i + 1];
  }
  const report = classify(valid ? opts : {});
  process.stdout.write(JSON.stringify(report) + "\n");
  process.exitCode = report.status === "unavailable" ? 3 : 0;
}
