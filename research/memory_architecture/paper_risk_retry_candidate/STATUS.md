# Paper risk: retry identity and release

**State:** Two bounded packets implemented and exercised in this directory only. No running worker or service is implied by this file. No change to the OrderGuard controller or gateway.

**Founder brief:** A rejected request stays rejected even if room opens up later. A user or agent may deliberately submit a linked *new* request; this triggers a new capacity decision. Asking for a review does not secretly lock up funds, and asking to cancel an existing reservation does not free funds. These are demonstrated behaviors of the paper reference, not claims about the deployed product.

| Packet | Evidence | Status |
|---|---|---|
| R-RETRY-01 | In a $100,000 paper limit, three $9,000 requests fit alongside a $70,000 opening position, the fourth did not. A lost delivery acknowledgment changed nothing. After a trusted synthetic cancellation and a **fresh interpreter** reopening the same SQLite DB, retrying the denied ID stayed denied. A linked fresh ID succeeded; replaying it created no second reservation. Changed payload froze only its book. | Pass on this fixture. Legacy controller mismatch described by the orchestrator remains open. |
| R-RECON-01 | Compared all four initial and twelve lifecycle decision/state prefixes with independently authored fixed expected values. A $4,000 partial fill did not free capacity; a terminal report of $5,200 cumulative booked the newly observed $1,200 and released only the remaining $3,800. Repeated receipt or incomplete snapshot could not release twice. Unverified close vs fixture-authorized close, unknown order, duplicate/conflicting ID, regressing or excessive fill and post-terminal correction tested. Unreserved review and a separately reserved wait responded differently to real capacity changes. | Pass for paper checks; no real venue receipt or approval flow verified. |

**Other evidence:** Four independently connected local callers crossed the same start barrier: three commits and one refusal; per-ID durable writes, final split and legal ordering checked. A single real interleaving is not a proof of race safety. The tests do not capture a witnessed per-transaction intermediate state for that concurrency check. Test suite: **7/7**. Sensitivity checks: **6/6 deliberately incorrect variants rejected by behavioral assertions**, including granting a stale denial, denying everything, crossing the cap, unauthenticated release, losing late fills and reserving unapproved review. Expected arithmetic comes from the pre-existing independent paper gate; the builder authored the candidate and test wrapper, so separate assessor signoff remains outstanding.

**Reproduce (from this directory; Python standard library):**
- `python3 -B -m unittest -v test_retry test_recon`
- `python3 -B sensitivity.py`

**Next eligible job:** independent reviewer compares the narrow implementation and in-process test wrapper to the frozen order-risk gate, then design a paper-only kill/restart at a transaction boundary and captured commit-witness comparison. The reopen shown here is a normal close plus a new process, not a simulated power failure. Keep gate closed on native-controller parity, authenticated Memory scope/cuts, versioned receiver authority, signed-policy race, real aggregation, pricing, settlement and external exchange adapters. One fixed synthetic price, instrument and currency; no broker, credentials, GPU, remote call, deployment or order dispatch. Stop a promotion on any unsafe approval, duplicate effect, false pass from deny-all, or unsubstantiated release.
