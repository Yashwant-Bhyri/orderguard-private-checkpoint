# Independent readback criteria, before inspecting the run

The requested gate is one *durably recorded due occurrence*, not one execution, scheduler uptime, or exactly-once delivery.

1. Use the actual closed bookkeeping and catch-up source images. Validate custody pins before and after. Compare the pre-stop frontier, first restart and second restart; use process evidence only if the producer retained it, not from a changed filename.
2. Distinguish the unchanged due boundary (effective time) from the first time the restarted system observed/recorded the missed event (known time). No lookup at the earlier cutoff may rely on later receipt merely because its effective time is early.
3. Bind the obligation instance to its selected book/cohort, original ID, deadline/rule version and occurrence ID if the native storage contract supplies them. One existing same-due sibling or separate-scope row must not be converted to a duplicate of this occurrence. Disclose gaps rather than infer membership from prose.
4. Reopen the durable occurrence after the second restart. Count by full identity, not display text. An inbox acknowledgment suppresses re-offering only its own identified occurrence; it cannot silently close a duty or mark an owner message delivered. Unavailable/failed delivery cannot be counted as success.
5. No independent writer, forge/mint, simulated notice, clock daemon, or external API. Reject an old positive material fact for a different duty. Positive claims are scoped to these files and checkpoints; absence of a local row alone is not proof nobody sent a message elsewhere.

Reference caveat: the current lab time Ledger's SQLite uniqueness is only (kind,key); its writer uses INSERT OR IGNORE and most bitemporal queries filter by seen. A repeated ID by itself is not proof its material content matches. The older C09 due-review adapter used an in-memory clock and optional paper-inbox receipt, not a durability witness. The prior Feb 3 linked review retained native before/after duty documents, but no independent scheduler event. This parcel needs the new producer's distinct retained state.
