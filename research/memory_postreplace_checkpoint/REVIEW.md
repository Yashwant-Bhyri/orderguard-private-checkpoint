# Non-author live process-loss verification

Base publisher unchanged: `a95c0404e2e7ba5f10d4c06f7b18e4b2f0eae302`. [Frozen dispatch checks](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7595690605).

From the checkout (Python with MCP available), run `PYTHONPATH=. python -B research/memory_postreplace_checkpoint/independent/replay.py` and compare stdout to `independent/observed.json`. The non-author uses separate fictional UTF-8 source and case construction and instruments the exact syscall boundary rather than calling the author path. It performed eight actual stdio evidence calls on two independently constructed roots. Original pointer opened before rename retained its exact old bytes. No original application ACK was observed. Real file and directory fsync completed before same-cut retry acknowledgment, without a new rename. A writer advance in the separate arm made the old retry reject and reads withhold until the new pointer was published. The author arm additionally exercised decision rebind and exact archival receipt replay.

This check is local POSIX process loss, not power-loss or host-restart durability, a production rollout, or delivery of an acknowledgment to an owner. Stock publisher, runtime defaults, authority and other drafts remain unchanged.
