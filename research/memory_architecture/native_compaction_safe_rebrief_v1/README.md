# Rebrief the affected session without carrying its old conclusion forward

The old paper session in book **A** had persisted the notice “Covenant confirmation pending,” genuinely passed through OpenCode compaction, and was still historically readable. A newer, separately enrolled native Memory head now said “Covenant confirmation received.” The wrapper refused to resume the old session. Importantly, it also refused to silently replace it: an explicit new-session grant for the new book, source, cut and time window was required.

- **Old A stayed closed.** The effective native database image and adapter receipt stream had the same hashes before and after; no existing session was edited or deleted.
- **Fresh A began empty.** It received a distinct native session ID and dedicated disposable HOME, no old session argument, no inherited user messages, no inherited native summary, and no old message/part IDs. Its first ordinary adapter request had no archival source. It asked OpenCode's actual `read` tool; the following request received only the new A/26 record as tool data. The fixed system control could not grant action authority.
- **The other session continued.** Separate synthetic book Q’s native database was unchanged while A was rebriefed. It then genuinely resumed its existing session. Its one ordinary callback replayed only Q’s previously recorded museum-crate inspection. No Q receipt was supplied to A, and no old or new A note was supplied to Q.
- **No fallback.** Attempting old A resume, a fresh session without a grant, a still-in-time grant for the superseded head or an A grant presented for Q produced zero OpenCode launches. No fresh target directory existed until the correct grant was admitted.

[Fixed acceptance contract](expectations.md). [Observed result](witness.json): SHA-256 `8627a9e04e92ccd664f0deaa14c624bf3c2e147036f47a992d8a4dbedf80ffe6`. At each eligible entry, the host selected the current finite fixture epoch and re-read the registered book using the native closed-export reader. The Q control uses its own tiny fixture, created by the actual Memory API (`build_q.py`). It is not a read of A’s unrelated private records. Each native runner had no network, OS read denial to other test homes, and write access only to its own empty/reused synthetic home. The only permission granted to its agent was the exact staged file.

Run in the Mac checkout:

    .venv/bin/python -B research/memory_architecture/native_compaction_safe_rebrief_v1/observe.py

This demonstrates an **opt-in, single-process research caller** with fixed local enrollment, not native platform tenancy, an independently authenticated grant issuer, concurrent linearization/TOCTOU protection, fleet rebriefing, an actual model verdict, owner delivery or an economic action. A fresh A/26 source being visible does not establish that a model interpreted it correctly.
