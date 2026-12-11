import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

const BASE = "62a21c886fb5eb60c7da755482fe7c865a89c974";
const ROOT = new URL("../../", import.meta.url);
const MANIFEST = "866a936e61843d4c770819d07667ac523ae3d389d54f7ca0857aea17d57563bb";
const files = [
  "research/offline_operator_deadline/deadline.mjs",
  "research/offline_operator_deadline/mixed_pane_cutoff.mjs",
  "research/offline_operator_recorded_cut/initial_copy.mjs",
  "research/offline_operator_recorded_cut_rehearsal/expected_fixture_receipt.json",
  "research/offline_operator_recorded_cut_rehearsal/rehearse.mjs",
  "research/offline_operator_status/nonverified.mjs",
  "research/offline_operator_status/pane_join.mjs",
  "research/offline_operator_wire/browser_intake.mjs",
  "research/offline_operator_wire/public_publish.mjs",
  "research/offline_operator_wire/surface.mjs",
  "research/offline_process_supervision/barrier.mjs"
];
const sum = bytes => createHash("sha256").update(bytes).digest("hex");

async function main() {
  if (process.argv.length !== 2) throw new Error("arguments are not supported");
  const manifest = readFileSync(new URL("./closure.json", import.meta.url));
  if (sum(manifest) !== MANIFEST) throw new Error("manifest");
  const record = JSON.parse(manifest);
  if (record.schema !== "orderguard.recorded-cut-rehearsal-closure.v1" ||
      record.base !== BASE || record.files.length !== files.length) throw new Error("closure");
  let expected;
  for (const [index, path] of files.entries()) {
    const pin = record.files[index];
    if (path !== pin.path) throw new Error("closure identity");
    const bytes = readFileSync(new URL(path, ROOT));
    if (sum(bytes) !== pin.sha256) throw new Error("closure bytes");
    if (path.endsWith("/expected_fixture_receipt.json")) expected = bytes;
  }
  // This is a release integrity check in a trusted immutable extraction,
  // not a hostile files/sandbox policy. Import no local code until it passes.
  const { rehearse } = await import("./rehearse.mjs");
  const receipt = Buffer.from(JSON.stringify(rehearse()) + "\n");
  if (!receipt.equals(expected)) throw new Error("fixture receipt");
  process.stdout.write(receipt);
}
try { await main(); }
catch {
  process.stderr.write("OrderGuard recorded-cut synthetic rehearsal refused.\n");
  process.exitCode = 2;
}
