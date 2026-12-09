# Existing receiver boundary (source inspection; not a run)

- Native `LedgerOrder` in `receiver/core/receiver-core.ts` has one requested quantity, order identity, price, aggregate notional and one of `held | filled | cancelled`. A HELD row and null fill price do **not** say a venue accepted 40 or executed 39. Native events carry seq/type/order ID/payload/hash; this does not by itself establish per-execution identities or correction semantics.
- `orders()`/ `events()` query the bound ledger. Exposed bridge `GET /snapshot` enumerates orders, whereas `POST /propose` is a command. Even if an exact replay would return a non-economic replay, replaying propose for status fails this parcel's zero-resubmission requirement. A targeted lookup may be implemented by an exact read-only local query; show which key/order/binding it used and what it did not learn.
- At the existing Python broker boundary, `ReceiverError.outcome_unknown` may be true after a lost reply but `broker.py` currently emits the wording “nothing was placed”. A detached projection must not inherit that conclusion. Running this new paper projection does not repair those existing consumers.
- At an unknown cutoff distinguish “zero *observed* fills here” from “zero executed”. No production order, actual venue, reservation release, or authority claim follows from this review.

Evidence: receiver/core/receiver-core.ts (LedgerOrder, replayOf, orders, events); receiver/bridge/serve.mjs (/snapshot and /propose); python/orderguard_guard/receiver_client.py (ReceiverError), broker.py (ReceiverPaperBroker.submit); docs/rms/10_PAPER_RECOVERY_CONTRACT.md. These are storage/client surface observations, not a black-box pass of the increment.

## Independently observed this packet, before candidate runs

Opened the builder's closed `fixture/held.sqlite` with SQLite `mode=ro&immutable=1`. SHA-256: `6f8a7ecd2da55d44e108cd9a0a4724cb81f900f7f6bb098c51198b96fb078f34`. Exactly one order for client `paper-40`, quantity 40, status `held`, NULL fill price, and precisely one native event of type `held` bound to the same native order. The source payload records 40 units and 40,000 **cents notional**. Neither the cents number nor the absence of another native event substantiates external fills, dispatch, finality, settlement, or release.
