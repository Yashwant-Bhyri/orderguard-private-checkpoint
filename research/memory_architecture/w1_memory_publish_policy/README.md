# Same-budget Memory publication: functional gate blocked

**Result: incomplete; retain fixed cadence as the existing research baseline.** No four-pair comparison ran. The shortened functional pair verified real commit, hold, caught-up controls and no stale proof but failed its preconfigured scheduled corrected-proof count in both arms. This does not establish comparative effectiveness, throughput, prolonged unavailability, availability SLO, or a reason to change a default.

## Reproduce and inspect

Use the pinned checkout on Linux x86_64 with the existing Python/MCP packages and libseccomp. The source checks the exact stock Memory/MCP trees and all four frozen research file hashes. It reuses the pinned mixed fixture/writer, publisher/verifier, final independent WAL/receipt checker and MCP oracle, changing only the prototype scheduler and its accounting. The inherited syscall filter, clean replay-only environment, per-scope stores/stock MCP and immutable archive remain in effect.

```sh
PYTHONPATH=python python -B research/memory_architecture/w1_memory_publish_policy/probe.py \
  --smoke --report /tmp/og-policy-smoke.json --raw-dir /tmp/og-policy-smoke-raw
```

The observed command exited 1 because both functional arms missed their recovery acceptance check. Omitting the smoke flag runs the functional pair as a prerequisite and then, only if it passes, four measured 30s+10s pairs (two orders per seed). The authored failure was fenced and bounded at 18.8s. Each subprocess has an 88s watchdog and the whole command has an 890s budget. The warning about the SDK lifespan setting is inherited and not the failure.

The sanitized checked witness preserves the first functional experiment, with per-ID receipt hashes in the pinned per-scope due order, complete status codes, exact proof/control samples, raw-disposable trace digests, opportunity ledgers/attempt times, and diagnostic counts. The top-level pair record is unedited runner output apart from the appended `failure_diagnostics` derived from the two already captured raw arm traces. Raw traces (use `--raw-dir`) also contain source/manifest sample windows, independent real WAL receipt details and detailed stock outputs; no replay or changed timing was used to add diagnostics. The authored raw arm digests are pinned in the witness. Timing and eligibility vary with actual host dispatch, so rerunning this synthetic test does not promise the same microseconds or missed slots.

## Policy mechanics

- Fixed keeps the original absolute 500ms nominal grid offsets (A +13ms, B +302ms). Late slots do not stack or trigger catch-up. Both policies share an eligibility read of the actual committed head and the same rolling admission cap: at most two builds in any half-open one-second interval, at most 80 timed builds over the real full horizon, one build at a time. Initial/final checkpoints are separate. Eligibility is distinct from stock trusted verify/build; latest authenticated prefix comes from a fresh read-only transaction in the unchanged publisher.
- Commit-aware only *wakes* from real post-commit notifications, after independent readback. It coalesces into one earliest pending timestamp, targets 100ms debounce without extension, requires at least 500ms between admitted builds, and polls the real source on an anchored 450ms watchdog to leave margin under the design's 500ms ceiling. Notifications neither authenticate source state nor choose a catalog cut. The frozen A hold overrides both schedulers.
- The policy audit measures realized admissions, actual verified rows and logical serialized hash-input bytes (not physical reads), staged export/manifest bytes, replacements and fixture fsyncs. Both are governed by the same cap but this does not guarantee the same realized work or slot alignment. A nominal grid tick can be rejected by the real rolling window when earlier dispatch was fractionally late.
- The decision logic uses all scheduled requests as the denominator, disaggregates exact/typed gap and held/recovery windows, measures p95 due through response parsing (final independent reconciliation is post hoc), and separately times first qualifying corrected reply from confirmed commit and from release. Time-weighted matched sampled intervals are diagnostic only. They cannot stand in for actual returned exact proof.

## What the functional pair showed

The new design requires one untimed functional pair and real recovery; it does **not** separately state a seven-second numeric threshold. Before execution, the rig inherited the pinned mixed fixture's same ≥3 *scheduled* exact corrected reads check, including in shortened smoke, with the three post-drain controls counted separately. Both arms used the exact same 204 due offers per seed (5s steady +2s burst; A hold +1.6–4.5s), actual WAL correction, scope separation, and the same field-level oracle. This was not the full 1,140-offer-per-arm study.

| Shortened smoke, seed 18019 | Fixed | Commit-aware |
| --- | ---: | ---: |
| Offers completed / independently read-back commits | 204 / 129 | 204 / 129 |
| A scheduled exact / typed lag | 3 / 51 | 0 / 54 |
| Confirmed held A lag | 15 | 15 |
| A scheduled corrected after hold, required ≥3 | **2** | **0** |
| A separate final exact corrected controls | 3 | 3 |
| B scheduled exact / typed lag | 3 / 18 | 7 / 14 |
| B exact / own lag while A correction confirmed and held | 1 / 7 | 1 / 7 |
| Realized timed builds A / B | 7 / 11 | 8 / 14 |
| Nominal fixed slots withheld by real rolling cap A / B | 1 / 3 | Not applicable |

A's actual manifest never switched during either hold; the correction was independently read back from the advanced WAL while requested proof was withheld. Both arms recovered at final closed cuts A=110/B=23, served all three exact corrected A controls and the exact B control, retained the exact historical original (earlier cut unavailable), and withheld both foreign-only keys. Across both arms, all 150 scheduled read replies were classified against committed/published states; there was no stale/cross-scope quote, missing offer, queue overflow, or worker error. The failed gate was **enough scheduled reads landing on the caught-up cut before the shortened trace ended**, not a verification bypass or inability to catch up once writes drained.

Fixed's rejected +6.013s nominal A slot illustrates rolling-cap/grid interaction. Commit-aware used more timed builds in both scopes and did not improve scheduled A availability in this short fixture. Neither observation is a qualified measured result or proof that a particular rejected slot would have yielded a specific read. No cadence, cap, threshold, fixture plan, product code, systematic host placement, or default was changed in response; no adaptive rerun or separate prior experiment was run. Reopening research would require a separately frozen functional-fit protocol and independent review, not treating this incomplete result as a performance win.
