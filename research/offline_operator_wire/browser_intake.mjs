// Browser-only handoff for a public card from the trusted local launcher adapter.
import { createOperatorSurface } from "./surface.mjs";

// Two 4096-byte ASCII spans may each double in JSON when escaped.
const MAX_STDOUT_BYTES = 32 * 1024;
const utf8 = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true });

function sortedKeys(_key, value) {
  return value && typeof value === "object" && !Array.isArray(value)
    ? Object.fromEntries(Object.keys(value).sort().map(key => [key, value[key]]))
    : value;
}

function parsePublicCard(stdout, exit) {
  if (!(stdout instanceof Uint8Array) || stdout.length < 3 ||
      stdout.length > MAX_STDOUT_BYTES || stdout[stdout.length - 1] !== 10 ||
      (exit !== 0 && exit !== 2)) return null;
  try {
    const json = utf8.decode(stdout.subarray(0, -1));
    if (/[\r\n]/u.test(json)) return null;
    const card = JSON.parse(json);
    if (!card || typeof card !== "object" || Array.isArray(card) ||
        !Object.hasOwn(card, "kind")) return null;
    // The launcher writes compact JSON with sorted keys. Round-trip equality
    // also rejects duplicate keys, which JSON.parse would silently remove.
    if (JSON.stringify(card, sortedKeys) !== json) return null;
    if (exit === 0 ? card.kind !== "evidence" : card.kind !== "launch_failure") return null;
    return card;
  } catch {
    return null;
  }
}

// Keep one intake per container, private to the trusted adapter. begin() must
// be called before launching, and its completion belongs only to that launch.
// Neither stdout nor exit establishes process provenance or run authority.
export function createOperatorIntake(container) {
  const surface = createOperatorSurface(container);
  return Object.freeze({
    begin() {
      const token = surface.begin();
      return (stdout, wrapperExit) =>
        surface.complete(token, parsePublicCard(stdout, wrapperExit));
    },
  });
}
