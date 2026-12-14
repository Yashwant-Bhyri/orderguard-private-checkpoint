# Independent matched-slot functional decision: no match, retain fixed baseline

Exact candidate `f490a5bfb6cc4b70ba4dd5d1d48b75e4224e7dfe` subtree `5f38290027d998bd58c90b80f173b5f421df643f`, frozen design `0733ef14f9d85f08eb0d406fd90354ababaf8f4e`, unchanged prior reference `4c2424c9aa6cff437de129aeb440f2b92f64a8e5`. The [screened author receipt](observed.json) hashes to `9a766f28fe34a53f61186b2f18bb8dbeea6ded3458c3a71464c72271b88ff80e`. Challenger's independent exact unscored pair `79a06a016a3926421e9cc2a0f043ee7e3ca984c6f30880c3f63395a6c2448b94` completed after one separately labeled infrastructure retry (initial invocation `f2662b9b19c3acac0b20c2aec8ae63513b7d5742650651c832d19c8cdb1fba92` failed ENOSPC while persisting raw output and is not scored). No policy, timings, input or threshold was edited. Independent valid retry raw fixed `74aab00be0921d5430e8006da9b5362b2224b349aeec2e2c792d5b3102540413`; aware `a3d8005357062bbad7781e036b3dbe5ce5f22e31cd474a7d358e4c1b664a6d08`.

| Functional fit, not measured | Fixed-grid placement | Commit-aware |
| --- | ---: | ---: |
| Scheduled/admitted/completed operations | 1,140 | 1,140 |
| Actual successful verified timed builds A/B | 32 / 40 | 32 / 40 |
| B pre-hold verified rows / logical bytes | 165 / 42,104 | 175 / 44,672 |
| A outside hold exact (author, of 252) | 12 | 2 |
| B outside hold exact (author, of 96) | 12 | 19 |
| A scheduled hold reads with lag and zero proof | 48 of 48 | 48 of 48 |
| B exact during confirmed A hold (author / Challenger, of 21) | 2 / 2 | 6 / 5 |
| A scheduled corrected exact after release | 10 | 1 |
| A release→first scheduled exact corrected (author) | 2.546 s | 21.620 s |

Orchestrator independently recomputed author rows, phase/slot counts, archived/final controls and bytes. The independently regenerated logical prefixes in the valid Challenger run replicated B pre-hold bytes: symmetric difference **5.918687%**, above frozen 5% even though the same 72 slots completed in each arm. This was the only work phase above the matching limit. The separate functional minima also failed: fixed B confirmed-hold exact was 2 rather than ≥3; aware A scheduled corrected exact was 1 rather than ≥3. Shared phase counts and actual caps did not manufacture a match. Every target nominal hold read was checked and withheld; the confirmed-after-correction interval has 42 of those 48 per arm. Both resumed exact final A/B at cuts 602/122; historical original remained exact, foreign proof withheld, final logical work matched. All named statistics are single unscored pair diagnostics (some B counts vary with scheduling), not a policy ranking. **Zero scored pairs began.**

**Decision:** `NO_MATCH_KEEP_FIXED`; retain the previous fixed 500 ms research reference, without claiming that prior different-work study is equal-work. No timing/threshold tuning, no comparison winner at equal actual work, and no default, release or model claim. **Next owner Research Architect**, if pursuing this question: a separately frozen timing-only experiment with actual identical verified prefixes and logical work, varying only publication visibility. Keep independent scope and stale/no-proof gates; treat it as a narrower question, not follow-on tuning of these slots.

**Worker snapshot at close:** Architect designed, Scout audited prior feasible slots, Builder implemented and ran author fit, Challenger ran independent fit, Orchestrator audited raw author counts, and Memory lead verified/published Git. All assigned work finished; next design queued, no benchmark or review still running.
