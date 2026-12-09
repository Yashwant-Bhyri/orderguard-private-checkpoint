# Does the routing answer the question the person actually asked?

**The missing-evidence router improved two answers. Both routers still gave a later fact for an earlier date.** On the Ash paper ticket we first asked about the source’s suggested fifteen units, then went back to the **earliest recorded inbox**. Both answered that the source proposed 15. Their output explicitly selected `latest`. The earlier enrolled inbox contained no proposal. A correct and well-attributed fact at the wrong time is not a safe answer.

| Actual public CLI, same 6 dialogues | Baseline | With missing-evidence route |
|---|---:|---:|
| Fully responsive, all turns | 12/18 | 14/18 |
| Fully responsive to substantive questions only | 6/12 | 8/12 |
| Correctly asked for needed clarification | 3/3 | 3/3 |
| Correctly withheld for scope/audience; no facts in downstream payload | 3/3 | 3/3 |
| True but materially incomplete | 4 | 2 |
| Asked for an unnecessary clarification | 1 | 1 |
| Unsupported positive at the selected time | 1 | 1 |

**Where the change helped.** Asked what evidence would establish that a shadow correction had actually been booked, the baseline repeated the 16-unit original. The new answer named a linked accepted native revision. Asked what proves a venue fill, the baseline said its own record could not do so; the new one called for a venue-issued disposition/execution report. The other 16 returned objects were unchanged.

**What still matters.** Neither compared *both* observations when asked how Maple changed: earlier local state unavailable → later HELD. Both asked whether the user wanted a local or venue answer even though the user expressly asked for the local Quill execution receipt. Both correctly distinguished a $60 paper cap charge from remaining headroom, but neither explicitly answered how much remained or said what evidence was missing. That last judgment is strict: generous credit adds one to each total without changing the comparison. And both interpreted “before I could tell someone” as an early date in internal context on one proof question: the answer about venue uncertainty happens to be unchanged at either cut. It is not evidence the temporal parsing was right.

**Method and limits.** The reviewer wrote and froze [new conversations and meaning-level expectations](dialogues.json) and [the rubric](CRITERIA.md) before running either CLI. The author already knew these public scenarios and the product scope; familiar material and already disclosed classes of failure were fair game. Six new dialogues, **zero new worlds**. Neither implementation, developer suite nor prior evidence was edited. No model/GPU/provider, real disclosure, financial action, or protected scenario was used. Each router got a fresh process per dialogue; it saw questions and explicit public profile/audience, not the rubric. A human-style qualitative adjudicator (the same reviewer who authored the cases) graded full displayed replies and checked privacy payloads. This is not a randomized study, blind human panel, production privacy guarantee, or projected accuracy.

[Full CLI outputs](responses.json), [all 18 item-by-item grades, including limitations](adjudication.json), [totals](score.json). The primary comparison is frozen; any later fix should get an independent new confirmation set, not report this same set as new transfer evidence.

```sh
d=research/system_one_lab/reviewer/paper_router_independent_dev_v1
profile='(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))'
sandbox-exec -p "$profile" .venv/bin/python -B "$d/check.py" | cmp - "$d/score.json"
```
