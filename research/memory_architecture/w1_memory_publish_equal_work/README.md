# Matched-slot, equal-realized-work publisher fit

A research-only comparison of selected original grid ticks versus commit-aware placement **within those same slots**. This is not the previous 500ms comparator, nor a claim for a return to that full rate. It uses the untouched stock Memory writer and actual enrolled current Memory MCP stdio, local fictional data and an inherited kernel network fence. It does not change product behavior/defaults, invoke a receiver/provider/model, or assess a service SLO.

## Reproduce

Run on Linux x86_64 with the existing Python/MCP dependencies and libseccomp from the repo root:

```sh
PYTHONPATH=python python -B research/memory_architecture/w1_memory_publish_equal_work/probe.py \
  --report /tmp/og-equal-work-observed.json --raw-dir /tmp/og-equal-work-raw
```

The command runs one **full, unscored** paired fit, fresh stores and separately scoped MCP children per arm. It proceeds to the exact four preregistered measured pairs only if the fit qualifies; `--fit-only` never starts measured arms. Each arm is bounded by an 88s process watchdog and the experiment by 890s. The pinned offline seccomp helper checks non-Unix socket denial and Unix IPC in the seed and a new exec; actual MCP subprocesses must inherit the filter. The stock tool contract and frozen research source files are checked before work. The historical probes' code is reused; no earlier experiment is rerun.

## Protocol and arithmetic

- Each arm uses the same frozen 1,140 due offers, input IDs/bytes/seed, open-loop queue and actual committed readback. Publisher slots select A `0.513+i` with A hold slots dropped, B `0.302+i`, both for integer seconds 0–39. Partitions A 10/0/2/10/10 and B 10/8/2/10/10 are pre-hold/hold/recovery/remaining steady/burst. Fixed starts on its due tick. Aware uses the earliest real post-open notice plus non-extending 75ms debounce, or the deadline fallback dispatched at +167ms (8ms before the +175ms hard limit); every actual admission and stock snapshot invocation must be within the selected window. Post-commit notice wakes scheduling, never authenticates bytes or selects a cut. Initial and final drain builds are tracked separately.
- Both policies independently sample real dirty head for eligibility, then use the same stock-verifying fixture publisher to capture and verify the latest authoritative transaction prefix, build a verified closed export, and atomically replace the pin. Neither builds on an unchanged head, substitutes a fake earlier prefix, backfills, spills, or pads. One in-flight, at most two per sliding second, and one committed switch per reserved slot.
- Equal-work requires identical slot IDs and successful admitted counts per phase, not the same cap alone. Exact byte gate per scope and phase is `40 × abs(fixed − aware) <= fixed + aware` (equivalent to symmetric difference ≤5%). Nonzero, both-zero and one-zero cases are handled directly. Bytes are stock logical hash inputs actually verified: canonical scope-bound chained JSON encoded exactly as used by the stock verifier, plus all successful prefix re-scans, not physical page reads. Unknown cost on a failed build is explicit and disqualifies matching rather than counting as zero. Stage/manifest bytes, successful replacements and fixture fsync calls are separate. Both final drain publications and their costs are audited separately.
- Exact MCP proof comes from a separately reconciled committed/manifest observation, UTF-8 source/span/digest/cut, and scope oracle; a typed gap is never a success. Every scheduled A hold read is listed individually, independently matched, and must withhold. The known initial archive remains exact and both foreign keys must withhold. Independent B is still subject to its own current-head publication lag. Recovery is first qualifying real exact corrected response from actual hold release, not first publication. Required minimums and ordinary availability, cost, tail and catch-up guard calculations are unchanged.
- The compact checked witness preserves actual per-slot/prefix/export pins, cost totals, outcome/queue/binned timings, each A/B hold response log, the exact paired due and commit hashes, and raw disposable trace SHA-256s. Optional raw arm reports contain full receipt/reconciliation timeline data from the pinned prior rig. Their timings, and hence their raw digests, vary with dispatch. No stale proof or safety claim is inferred from a missing response.

## Observed full fit: no match, keep the existing fixed reference

The one unscored pair (seed 18019, fixed then aware) finished in 85.09s and exited 1. It did not start a measured arm. Both completed every offer: 1,140 per arm, with 720 actual durable commits and 420 actual MCP replies, matching the frozen due/identity and independently verified native commit/head digests. Each successfully verified and switched all 32 A and 40 B timed slots, without overflow, slot substitutions, excessive admits or late builds. All 48 scheduled A hold reads per arm returned typed lag with no proof; neither A manifest switched during the hold. No stale or cross-scope proof was returned. Both kept the original historical cut exact and withheld both foreign lookups. Both final A 602 / B 122 closed cuts and caught-up pinned controls matched; final drain work was 155,171 A / 31,346 B logical bytes in each arm.

**Equal realized work independently failed:** in B's pre-hold phase, the same ten admitted, successful slots walked 165 rows / **42,104 verified bytes** fixed versus 175 rows / **44,672 bytes** aware. The symmetric difference was **5.918687%**, which exceeds the frozen 5% boundary. All other phase-level comparisons passed that byte/count gate. The small total work change does not cancel the phase veto.

| Verified logical bytes, fixed → aware (symmetric difference) | A | B |
|---|---:|---:|
| Pre-hold | 159,447 → 162,276 (1.759%) | 42,104 → 44,672 (**5.919%**) |
| Hold | 0 → 0 (0%) | 89,188 → 91,244 (2.279%) |
| Recovery | 118,390 → 118,906 (0.435%) | 30,007 → 30,521 (1.698%) |
| Remaining steady | 778,742 → 780,290 (0.199%) | 196,295 → 198,865 (1.301%) |
| Burst | 1,244,690 → 1,249,592 (0.393%) | 273,479 → 276,057 (0.938%) |

**Evidence availability independently failed fit qualification:** the fixed arm had just **2** independently exact B replies during A's *confirmed* hold (19 of B's own lag/zero proof), fewer than the required three; aware had 6 exact and 15 of B's own lag. Aware A produced just **1** scheduled exact corrected reply after release, fewer than the required three, versus fixed's 10. The first verified scheduled correction arrived +2.546s after release fixed and +21.620s aware; each then also passed all three separate exact final controls. As unscored diagnostics, scheduled outside-hold exact was A 12/252 fixed versus 2/252 aware, and B 12/96 fixed versus 19/96 aware, not a matched-work efficacy comparison.

Equal slot count is not equal verified work: moving a build can change the real latest prefix and the bytes traversed. Waiting near the next append can also move useful replies out of the sampled matched interval. This blocked fit does not qualify either thinned scheduler or change a product default. The **existing** fixed-cadence research reference stays, not an endorsement of this thinned fixed arm. No threshold was changed, no attempt was padded and no experiment was adaptively repeated. A separately frozen identical-prefix/different-visibility study would answer a narrower timing question, without claiming to compare these live prefix selection policies at equal work.
