# Can current account/report readers see an original execution receipt?

**They can still read the whole paper fill, but cannot cite its publisher or signed occurrence from the snapshot.** The independent original reader one directory up is required for those claims.

| Frozen native source | Existing Python broker (100,000 USD input opening cash) | Existing MCP report: “B filled” | “The local execution publisher signed this occurrence” |
|---|---|---|---|
| Cut 2: A filled 40; B held | 40 SYN, modeled cash 99,600 USD | contradicted | no order-state check; coverage none_decided |
| Cut 3: B approved and filled 60 | 100 SYN, modeled cash 99,000 USD | supported | same, even though the original now exists for B |

A's filled status was supported in both. These are locally modeled balances, not settlement, verified available cash, or an owner notification. In particular the plain “ok” on the publisher sentence is not attestation. Only the separate pinned-source validator checks a signer, occurrence, scope and cut.

**Compatibility boundary.** `snapshot.cjs` pins and opens two closed native SQLite archives read-only, verifies their enrolled heads, and calls the real receiver's snapshot method on its prototype with a read-only database and in-process statement cache. It projects exactly the four keys in the existing GET handler. This exercises that method, **not** the writable constructor or a booted HTTP bridge. ReceiverCore rejects opening a source-enrolled schema-2 database without its elected source configuration (`receiver/core/receiver-core.ts`, boot enrollment check); this is not evidence that a default bridge can serve this archive. The HTTP seam supplies only GET /snapshot in memory to the actual Python Receiver, ReceiverPaperBroker and check_owner_message(final=False); all other requests fail. No transport, message delivery, trade or correction. Neither the rule checker nor account reader is a signed receipt verifier.

Re-run offline at the checkout root (macOS, existing local dependencies):
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' .venv/bin/python -B research/order_engine/paper_original_effect_readback_v1/compat/consume.py
```

Two cuts, six mock GETs per cut. Reference output `observed.json` SHA-256 cea4baa6371dcf2990da9beb4855d245a7433925a19bbb3e074ec0dc1a079083.
