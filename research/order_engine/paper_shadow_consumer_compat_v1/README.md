# What the stock SDK and owner-report checker do with a shadow correction

**No shadow proposal changed the accounting. A report can nevertheless sound more certain than its evidence.** On a physically pinned paper book, the receiver had booked a 16-unit buy and an unrelated 3-unit buy at $10. The independent shadow review separately authenticated an empty inbox, a source proposing **15 instead of 16**, and a disputed version with competing proposals. These are alternative inboxes against one unchanged native cut, not three consecutive economic revisions.

| Same native head, different shadow inbox | Plain SDK positions | Modeled cash (USD; supplied opening $100,000) | Report about 15 |
|---|---:|---:|---|
| Empty | 19 SYN | 99,810 | Not established |
| Valid proposal to replace with 15 | 19 SYN | 99,810 | Not established |
| Conflicting proposals; no winner | 19 SYN | 99,810 | Not established |

“Order [ID] filled” was supported. “Order [ID] filled 15 units” was unverified. The important catch is “The corrected booked quantity is 15 units”: the report check returned **ok with zero checked claims**. Combining that sentence with the true fill-status sentence returned **ok, partly decided**, with one unknown. Looking at the top-level verdict alone would be misleading. Applications should display the checked claim or quote the booked 16 and the proposed 15 separately; a shadow note is not an accounting instruction. No observation of a venue, settlement, available capital, or owner delivery.

## What was exercised

1. An explicit fixed custody-manifest digest and three distinct exact shadow heads, checked with the real sidecar public verifier; it can see the proposed number, but cannot book it. Only the operator-side experiment reads the sidecar; **no attachment ever enters the default snapshot**.
2. The existing `ReceiverCore.snapshot` method on an independent immutable SQLite connection per branch; actual verified event head, policy scope from the pinned native book, same four fields as the bridge's GET handler. The Python HTTP transport accepts only that one GET in memory. The actual `Receiver.snapshot`, `ReceiverPaperBroker.positions/cash`, and `orderguard_mcp.core.check_owner_message(final=False)` run unchanged. Each branch made seven local mock GETs. Full snapshots were byte-equivalent after canonical JSON serialization; so were all four complete MCP report responses, not only their displayed conclusions.
3. **Read compatibility, not a live bridge.** Stock `receiver/bridge/serve.mjs` omits `paperExecutionSourceV1` when constructing a writer. Native `receiver-core.ts` refuses source-less startup on the enrolled schema-2 ledger; its existing source fixture explicitly exercises that refusal in `paper_corrective_lifecycle_v1/original.cjs`. We did not launch a writable bridge, recreate those controls, submit a trade, create a key, or issue any proposal. The existing read projection above does not grant the missing writer enrollment.

Run at the checkout root using the already-installed local Python and Node dependencies:
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' .venv/bin/python -B research/order_engine/paper_shadow_consumer_compat_v1/run.py
```

[Observed complete three-way comparison](observed.json): SHA-256 `9bc44a28533370cd873c40dfef012d6f625241011593be3fea03347bd8ae1e34`. This tests four real sentences, one paper book and one currency. It does not promise that arbitrary prose, an enriched future wire, or all reporting clients will preserve that distinction.
