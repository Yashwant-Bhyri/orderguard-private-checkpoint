# Recover the exact original after the caller dies

The paper SDK now has an **opt-in, capture-only** receiver endpoint. It records one caller attempt permanently **before the hypothetical transport boundary**. There is no downstream transport. After a caller process dies without returning an SDK result, a new interpreter can recover the original key, material order, fingerprint, caller, book and configured receiver generation. A missing or unverifiable record means unknown, not “nothing was sent.”

## Reproduce

From the Bud checkout on a POSIX host with the existing dependencies and native Node SQLite reader:

```sh
D=research/order_engine/paper_caller_anchor_v1
P=.venv/bin/python
w=$(mktemp -d)
# Explicit first-time enrollment ONLY. No implicit initialization during capture or recovery.
"$P" -B "$D/cli.py" provision "$w/attempt.sqlite" > "$w/operator.json"
"$P" -B "$D/cli.py" recover "$w/attempt.sqlite" --enrollment "$w/operator.json"
# Intentionally terminates the interpreter with code 73 after durable recording,
# before the SDK can create or save a response. No network/venue/order is involved.
"$P" -B "$D/cli.py" capture-crash "$w/attempt.sqlite" --enrollment "$w/operator.json"
"$P" -B "$D/cli.py" recover "$w/attempt.sqlite" --enrollment "$w/operator.json"
```

Before capture: **no eligible anchor, no lookup, no retry**. After the crash: **paper-40, SYN buy 40 at the limit of 10**, recovered from the caller's stored original (the separately retained configuration has a material fingerprint, not the quantity or limit). A separate pinned native fixture at its commit 1 reports the matching original as HELD with $400 recorded reserved. That record **predates this rehearsal**. A match cannot establish this attempt caused it, remote delivery, working units, settlement, or present permission to release funds. Neither the capture nor recovery creates a paper order. Do not call any captured amount available capital.

## Ownership and trust

- `python/orderguard_guard/paper_attempt.py` is packaged with the existing Python SDK. `provision(...)` sets up a single slot in a new, exclusive SQLite file and returns a random store/intent generation plus a caller-pinned scope/epoch/key and normalized material fingerprint. Protect the database directory and retain the returned `Enrollment` separately in operator configuration. The example stores them in one temporary directory for convenience, **not** as an independent custodian. If config or startup identity is missing, refuse; do not manufacture a new enrollment to resume the old attempt.
- `OrderRouter → ReceiverPaperBroker → CaptureOnlyPaperReceiver.propose_once` is the actual SDK route tested. The capture compares exact key and material fingerprint, verifies the original enrollment, and commits the previously unseen full material record / unresolved phase under `BEGIN IMMEDIATE` (DELETE journal, EXTRA synchronization and fullfsync requested). A competing process or replay cannot replace it. Existing anchors remain unchanged. These are caller-intent records, **not** cash, reservation, order or delivery ledgers. A bare SDK `OutcomeUnconfirmed` is not evidence the anchor was written: use `read_original` on the exact independently configured slot.
- `read_original(path, enrollment)` opens the database read-only with no create or fallback, validates the stored config, canonical action, SDK byte fingerprint and complete claim digest. It returns no terms if verification fails. The example `recover` then invokes the real no-egress native `paper-v2-shadow.mjs` read on only the pre-enrolled sealed paper snapshot, bound to the original key and material terms. The two owners' local clocks and receipts remain separate. The demonstration gate is an inert fixture allow, not risk approval.
- **No automatic retry or send on any result.** Restoring a pre-claim snapshot can hide a real later attempt; this reader returns no anchored original in that view, not a “never submitted” answer. A checksum is not an external freshness oracle. Restoring both operator configuration and store, attacker-controlled local bytes, storage that ignores fsync, post-proposal receipt handling, multi-host fencing, or proof of delivery are not solved. An independently acknowledged monotonic frontier and authority-specific remote dedup are prerequisites to considering a real transport. Standard MCP, normal SDK brokers and all economic tables are unchanged. This first implementation covers one expressly enrolled original intent, not enumeration of undocumented legacy attempts.
- Pinning the independently known scope means matching a configured source association; it is not verification of a real broker identity or signing authority.

## Acceptance and frozen examples

```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' \
  .venv/bin/python -B research/order_engine/paper_caller_anchor_v1/check.py
```

The check kills a genuine caller interpreter, resolves its original from a new process with no persisted SDK return, and inspects the real native snapshot. It also restores the pre-claim image, presents wrong-scope/epoch and missing enrollment, corrupts and re-hashes a changed quantity, checks duplicate and changed requests preserve the original bytes, and starts two independent SDK callers against the same slot (exactly one new claim). No transport runs, and operator reads do not modify the caller or native stores. The [positive read](readbacks/anchored.json) and [unknown read](readbacks/unknown.json) came from separate actual interpreter invocations with file writes and network denied; their pins are in [pins.txt](readbacks/pins.txt). The negative wire deliberately carries no independently attributable subscriber identity.
