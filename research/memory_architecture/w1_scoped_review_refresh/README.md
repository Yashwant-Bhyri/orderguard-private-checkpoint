# Refresh only the ticket touched by a correction

From the Bud checkout, run:

```sh
.venv/bin/python -B research/memory_architecture/w1_scoped_review_refresh/refresh.py
```

[Normal operator output](clean.txt): one scoped operations correction makes the T/A ticket ready to close instead of asking operations. The T/B ticket still needs a match; the change did not involve B, so there was **one**, not two, fresh ticket-reader calls. Add `--missing-source` to see the [consequential control](missing.txt): same notice, no attached corrected literal, old recommendation withdrawn, affected ticket open with no replacement evidence. B remains untouched. Add `--json` to inspect per-ticket previous and active recommendations, source IDs/digests, cuts and actual reader invocations. Nothing changes either ledger, a ticket, a source file or an owner's notifications.

**Real modules used:** the queue imports the existing lifecycle simulator's `Desk.event` intersection dispatcher and supplies a scoped inspect callback that runs the actual `w1_scoped_paper_ticket_review/ticket.py` in a separate process. That reader already checks the actual native paper snapshot, actual Memory span and typed finding; the refresh matches that proved span's source digest to the delivered correction. It does not make decisions from the event name, finder revision or a text heuristic.

**Cutoff model:** both questions concern valid tick 50. Their knowledge cuts are per scope. The two baseline reads restore the last views: A at 10, B already at 20 (including B's earlier booking-reference correction). The delivered notice advances A to 20 only. B stays explicitly at its prior cut; it is never represented as rechecked on this notice. Baselines are re-created each invocation, not a persistent daemon. This small dispatch relies only on the two enrolled scope/key dependencies and the supplied sealed fixture inbox. No real-time feed completeness, distributed invalidation or authoritative currentness claim.

**Missing ≠ a new negative finding:** in the control the correction notice still supplies the predecessor and successor source digests, but the queue's sealed inbox truly contains no literal attachment. The prior result is retained as *historical*, not used as an operative finding. No new reader call is made against a different input bundle to mask that missing delivery. This does **not** claim the original archived Memory DB lost its copy. Source or scope mismatch, stale predecessor and malformed pins fail closed. There is no writer, broker, network or pricing dependency.
