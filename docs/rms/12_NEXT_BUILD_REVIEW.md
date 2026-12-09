# Build the second ticket, not another test harness

**Decision:** keep the $600 case as the first working example. Next, let an operator review a *different* paper ticket without editing code. Do not add a reservation writer, extra agents, or another certification framework for this step.

**What works today.** I ran the actual one-command reviewer from the fork root, then reran it with only the correction missing:

    python3 -B research/memory_architecture/w1_paper_review_single_story/review.py
    python3 -B research/memory_architecture/w1_paper_review_single_story/review.py --missing-correction

Both exited 0. In both, native O1 originally held $600, is now locally cancelled, and has $0 still reserved **for this order**. With the matching operations note, the answer was “ready to close”; without it, “keep the internal ticket open; ask operations.” That distinction solves a real review question: local cancellation is not confirmation that operations reconciled the ticket. Neither run closed a ticket, sent a notice, or released funds.

**What is still staged.** The CLI pins one case, one order and two memory cuts. Its fixture verifies the literal note, native order identity and snapshot; the recommendation then branches on the authored correction revision r2. It cannot yet review a newly supplied ticket, and a revision number is not a reusable rule for deciding whether a correction resolved something. The historical note and today's local order state do not jointly reconstruct the native ledger at the earlier cutoff.

**Smallest next product.** Add one typed, read-only entry point: review a ticket by its scoped ID and requested evidence cutoff. The operator supplies a preapproved local case index; a caller cannot grant itself another book by changing a label. Resolve the linked paper order and an attributable, structured operations finding (matched, unresolved, or absent) from existing readers. Return a recommendation, original vs current paper state, one source citation the operator can reopen, and the next human action. Keep the original O1 example. Add O2 with a genuine, later correction that says **still unmatched**. If O1 is ready, O2 stays open, and missing evidence gives a useful request instead of “zero” or “closed,” ship this slice. No ticket mutation, model comparison, dashboard redesign or production integration is necessary.

**Simulator boundary.** The proposed w1_review_lifecycle_sim can drive that same public entry point with ordered fixture events and compare the answers against independent expectations. Do not give it a second decision engine or credit generated timelines as native writes, observed load, or user validation. Its completed output was not available at this review; do not hold the ticket entry point for it.
