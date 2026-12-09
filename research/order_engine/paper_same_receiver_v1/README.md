# One paper request, one receiver, one missing reply

```sh
.venv/bin/python -B research/order_engine/paper_same_receiver_v1/journey.py
```

One request to buy 40 fictional SYN units at a $10 limit crosses the real Python paper SDK and is delivered to **one new local receiver**. It records a **HELD** order with **$400 reserved**, not a fill. Its deliberate after-commit fault prevents a decision reaching the caller. The SDK returns `OutcomeUnconfirmed`; the sender exits normally. In a fresh interpreter, the same original is identified without another request. Before the closed receiver is available the unsent owner draft says its disposition is unknown. Once available, the draft can name that exact paper order and say it is held. Neither draft claims a venue ACK or owner delivery.

The command makes a fresh temporary workspace and cleans up only its own generated directory. `--json` prints both recovered public results and the separate sender result. To retain a controlled workspace and inspect it between stages:

```sh
P=.venv/bin/python
C=research/order_engine/paper_same_receiver_v1/journey.py
w=$("$P" -B "$C" new)
"$P" -B "$C" send "$w"
"$P" -B "$C" recover "$w"   # caller anchor visible; no separately enrolled receiver cut
"$P" -B "$C" seal "$w"      # local fixture custodian pins the now-closed original receiver
"$P" -B "$C" recover "$w"   # same caller anchor, independently re-opened actual paper evidence
```

Use `send` only for the new disposable setup, never as recovery. The dedicated fixture accepts one specific canonical action; there is no user-selected venue, destination URL, recipient, symbol, or account. Working Node, SQLite (the existing fork toolchain) and already installed `tsx` dependencies in the checkout or sibling OrderGuard worktree are required. No installation, provider, signing keys or broker credentials are used.

### The actual boundaries

1. **Before handoff:** `OrderRouter → ReceiverPaperBroker → AnchoredLocalPaperRoute.propose_once` uses the existing native Python caller-owner `paper_attempt._capture`. Only a newly committed matching slot can enter the local test transport; existing or mismatched slots do not. The canonical order and unresolved phase are durable before the SDK's `Receiver.propose_once` invokes its client.
2. **One transport, zero sockets:** the HTTPX client has only a fixed `MockTransport`. Its one HTTP-shaped request is passed verbatim by stdin to `one_local_delivery.cjs`. Before opening an economic ledger, that child independently reopens the durable caller SQLite read-only and verifies the stored anchor, hash, enrolled scope, original ID, units, price and side against the received bytes. It exclusively creates one fresh file and invokes the real `ReceiverCore.propose`. The fixture uses an unsigned local demonstration mandate and fixed reference price; it is not a review of real risk or signed authorization.
3. **Lost reply:** the existing `B4FaultScheduler` fires **after native commit, before reply**. The actual native core reopens its persistent file and throws `FaultCrash`. The test child catches only that fault, closes and exits 75 without a decision. The mock translates that into a lost response. The sender did **not** hard-crash mid-dispatch. The earlier [caller-only hard-exit test](../paper_caller_anchor_v1/README.md) remains distinct.
4. **Recovery:** another interpreter opens only the original caller database and verified, closed receiver. The local custodian's `seal` pins one physical image, scope map, mandate/receiver epoch and exact native event head. Recovery invokes the existing `paper-v2-shadow.mjs` on that image; it verifies the native chain, order identity and native canonical-action hash. The material row is then read from the same pinned bytes and checked against the caller terms and native event. Different material, source, scope, or missing custody suppresses the receiver fact rather than inventing a fill, release or retry. No mutating native route is used in recovery.
5. **Owner readout:** the actual `check_owner_message(final=False)` receives a read-only projection of the same verified native row. It supports the narrow HELD sentence for that order. The unavailable-source control gets no decidable paper state. Reports are drafts; this surface cannot certify total holdings, spendable cash, venue state, dispatch receipt or message delivery.

**Reviewable evidence:** [send](readbacks/send.json), [unknown](readbacks/unknown.json), [held](readbacks/held.json). The [five source inputs](inputs/) are literal closed fixture files from the very same run, not recreated from the outputs; [pins](pins.txt) cover all eight files. `caller.sqlite` contains the single unresolved attempt; `receiver.sqlite` contains the only paper economic record. The two owner stores do not share a transaction or clock. One raw close-pin is a local custodian assumption, not independently notarized freshness. The two saved reads used OS-denied network **and writes**. The sender and source custodian used OS-denied network. No change to the normal SDK/MCP route, no Futu/venue path, order release, notification, or retry authority.
