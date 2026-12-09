# C09 | A clock says “review due”, not “obligation failed”

A print is in transit between galleries. A paper owner gave the North desk a dated duty to review custody evidence. The worker's last check was **14 December 2026 at 17:00 UTC**; it returned **15 December at 15:00 UTC**. The native clock placed the review at **14 December 20:30 UTC** (15:30 New York). Catch-up surfaced one stable, scoped `review_due` candidate. The source says nothing conclusive about the object arriving, money moving, or what the human did; **completion is unknown**.

**Reuse rather than a second scheduler.** The [C09 PRD digest](../../../docs/prd/digests/C09_time.md) identifies missed moments, silence and dated promises. [The existing TIME core](../../system_one/components/time/core.py) and [market/date clock](../../system_one/components/time/clock.py) already implement `Ledger.sign`, one-shot `trigger:date` rules and `Ledger.due`, with a unique occurrence row; its [original tests](../../system_one/components/time/test_core.py) already exercise restart and catch-up. The adapter calls these existing methods against a throwaway **in-memory** ledger, never against a live process or persistent source. It replays only a closed synthetic paper input with `act:review` under a caller-specified UTC window. It does not run the agent/service loop in `rsworld.jobs`, any external action from the native clock's suggested next step, or the foreman clock's wall-clock checks.

**What the adapter adds:** a stable occurrence derived from scope, obligation, rule revision, deadline and purpose; separate input evidence for an externally acknowledged candidate vs an evidenced completed review. The replay after an inbox receipt produces no candidate even in a fresh process. A missing acknowledgment reoffers the same stable ID rather than silently losing the review. A different scope's acknowledgment cannot suppress this review. An observed discharge requires the paper registrar's scoped, version-bound record, not an inbox acknowledgment or the absence of a message. C09 speaks about the *review*, not the fulfillment of an underlying physical or economic obligation.

**Evidence, not live effects.** Eight fresh local CLI processes exercised pre-deadline, offline catch-up, unacknowledged and acknowledged replay, wrong-scope acknowledgment, independent South both before and after its own due time, and a separate direct review-discharge attestation. Stable [observation record](observed.json) SHA-256 `9395877d4cf4ce9fdfebb6cc768894c068b75641b7c6eb47e56fd1da71a731ce`. Six local tests include exact deadline, future and wrong-instance receipt rejection, obsolete completion and a mismatched trusted digest. No real notifications, web access, models, exchange, order calls or changes to inputs. No production service, continuous monitoring, actual recipient delivery, cryptographic identity or exactly-once transport guarantee. Fixed one-date rule only; the fixture's owner/registrar assertions and pinned receipt-bundle trust are simulated.

**Interface:** schema `og.paper.due-review/v1`. Output `state: not_yet_due | review_due | already_acknowledged | review_already_discharged`, `completion: unknown | review_discharge_evidenced`, optional stable occurrence and proposed review item, `external_delivery:not_attempted`, `action:none`. The paper window is (after, through]; a historical occurrence still unacknowledged is explicitly labeled as backlog instead of lost.

```sh
python3 -B adapter.py --snapshot fixture.json --scope North-gallery \
  --paper-after 2026-12-14T17:00:00Z --paper-through 2026-12-15T15:00:00Z
python3 -B adapter.py --snapshot fixture.json --scope North-gallery \
  --paper-after 2026-12-14T17:00:00Z --paper-through 2026-12-15T15:01:00Z \
  --receipts paper_inbox_ack.json --trusted-receipts-sha256 \
  2edd801647a9ca1ee22ca2678c1cb3a10e23fffc77853ebc5cb16e3b048cfea2
python3 -B demo.py
python3 -B -m unittest -v test_c09
```

The independent South fixture shares the *local* obligation ID; it does not share rule identity or authority. Receipt signatures are not validated in this packet; the caller must supply a trusted bundle digest, never treat a supplied self-hash as authority.
