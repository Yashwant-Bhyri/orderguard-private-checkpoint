# Offline Memory view: a late pending notice beside current evidence

Synthetic research only. Base `c0b6bd47b4f7e6b33d8fd32c3e1db731ca37f2c8`. The earlier existing-view reservation stays closed. This is one local, opt-in CLI; no native MCP tool, queue, service, conflict selection, or default change.

## Operator behavior

In this fictional gallery book, the earlier C1 notice (sequence 2) is still pending even though C2 (sequence 3) was acknowledged during fixture setup. When the operator presents the exact C1 notice ID, a single output shows it as **historical and pending**, while a separate stock read verifies C2's “Gallery illuminance: 47 lux.” at UTF-8 body bytes `[18,46)`. The notice is not evidence; acknowledgement does not authorize action. In the stale-publication control a separate producer advanced the writer to C3 without publication. On a fresh invocation C1 stays historical/pending and the current slot says **current evidence unavailable**, with no cached C2 body. The layout, subscription, frozen cuts, review key, and tenant/book/generation are supplied by the synthetic host, not inferred from notice text. The observations are sequential, not atomic.

## Exact commands and captures

From repository root, with MCP-enabled Python (no service or provider is started):

```sh
python -B -m research.p3_late_notice_offline.verify > /tmp/late-notice-replay.json
```

The runner invokes the actual CLI (including a direct CLI control), with this shape:

```sh
python -B -m research.p3_late_notice_offline.display \
  --pin HOST.json --pin-sha256 EXACT_PIN --layout LAYOUT.json \
  --subscription SUBSCRIPTION.json --inbox INBOX.sqlite \
  --tenant TENANT --book BOOK --generation GENERATION --review REVIEW_KEY \
  --notice-id EXACT_C1_ID
```

The fixture helper and runner document the pin fields. They bind the exact subscription including prior review-receipt hash, the layout and shard, the enrolled review root, and the exact C1/C2 cuts. The display resolves the notice only through the pinned read-only inbox. Current evidence comes from one existing `entrypoints.read_shard` call on each valid scope invocation and is not inferred from either inbox row. Current is bounded to the explicitly enrolled C2 cut. If a read fails or returns another cut, the display does not extrapolate. Input validation and audit instrumentation are research controls, not evidence of a hardened host boundary.

[Author capture](capture.json) keeps display JSON separate from inventory JSON (raw IDs are exact per run, but a recreated layout can change IDs because layout identity binds physical files). Each of two author runs exercised ten audited display subprocesses plus a direct CLI control. Each run counted six stock current reads, six inventory reads **from the audited display**, and twelve read-only SQLite connects; four wrong-scope controls performed zero of each. Foreign/missing/acknowledged IDs and a foreign inbox did not disclose the notice. The separately captured target/foreign inventories matched before, after C2, and after lag. The observer opened SQLite read-only, the harness blocked write/transport APIs and filesystem writes, and file hashes/modes matched within each control baseline. Setup writes and the intentional producer-only lag transition are outside the display. Exact C2 span and verdicts matched on replay; physical IDs need not match across fixture directories.

## Independent review still required

Profile 4's named Sol evaluator `applicability_eval`: author did not independently approve this. Freeze separate fictional source bytes, distinct notice IDs and two cut expectations before observing the CLI. Establish C1 pending/C2 acknowledged in separate setup, retain and independently hash the trusted synthetic host pin, run the actual CLI as shown, and separately capture stock inbox inventory before/after. Recompute C2 exact byte interval and digest from your own fixture; force a later writer advance without publication, verify no cached C2 span, and exercise an actual foreign ID/scope. Report exact commands and an independent receipt. This prototype verifies neither publication/catalog identity for native adoption nor delivery, model consumption, or authority.
