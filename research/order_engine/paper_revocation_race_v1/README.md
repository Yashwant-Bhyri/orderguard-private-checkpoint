# When a mandate changes after the precheck

A local paper request to buy **40 SYN at $10** passed the actual signed Python precheck. The same receiver then read the mandate as active. Before it could commit the order, the native revocation hook revoked **that mandate**. Its transaction returned **denied: mandate_revoked**. At the verified closed cut: one mandate-revocation event, **zero order rows, zero reserved cents**. The rejection is a real locally observed reply, not something inferred from an empty list.

| Fictional case | Actual receiver result | Closed ledger |
|---|---|---|
| Race: mandate A, revocation between active check and commit | Native denial reached the caller; SDK returned non-transient `Reject` | One mandate-level `revoked` event. No order, fill, or hold |
| Unrevoked counterfactual: same signed policy A, separate native generation | SDK received one full simulated fill | One `filled` event/order, 40 units at $10; $400 fill notional, zero held reserve |
| Independent healthy mandate B | One preceding simulated fill; no calls to B during A's revocation | B's full receiver bytes and returned review remained unchanged. This is not a shared-account or broker isolation claim across a common writer |

**What can the successor say?** With the retained local SDK/native call response: “The receiver denied this original request because its mandate was revoked.” Without that separate return: “The mandate was revoked and no order or hold for this request was recorded at this cut. I cannot establish the reply from the ledger alone.” The native event does not name the request, so a durable per-order rejection cannot be reconstructed from it. The caller’s original pre-handoff record is never rewritten as an ACK. No venue outcome or owner delivery follows from either read.

### Inspect without running a new order

```sh
D=research/order_engine/paper_revocation_race_v1
.venv/bin/python -B "$D/campaign.py" read "$D/cases/race"
.venv/bin/python -B "$D/campaign.py" read "$D/cases/race" --ledger-only
(cd "$D" && shasum -a 256 -c pins.txt)
```

To repeat offline using fresh private temporary SQLite files, run `.venv/bin/python -B research/order_engine/paper_revocation_race_v1/campaign.py`. Add `--keep` for a new disposable folder. The reader does not call the SDK sender or start the native writer; it opens the economic source with `mode=ro&immutable=1`. The actual readbacks were repeated in new processes with network and filesystem writes denied. The full reference run had network denied. Test dependency resolution uses already-installed Node/tsx packages from this checkout or its sibling; no downloads, service, venue, provider or user credentials.

### How the two records fit

1. The controller generates one ephemeral test signing key, signs the fixture mandates and discards the private key. Only the public key and signed synthetic policy are retained. Python `OrderGate` and native `SignedPaperPolicy` verify the same policy; the actual native policy ledger ID is obtained at initialization and binds the caller's `receiver_epoch`. Distinct native ledgers never share an incarnation even when the signed policy is identical.
2. The genuine Python `OrderGate.evaluate` observes zero prior usage and an unrevoked mandate at genesis; uses its signed reference price; verifies allow-list, amount, limits, expiry and signature. `OrderRouter → ReceiverPaperBroker` durably claims the existing caller slot before invoking `Receiver.propose_once`. The one HTTPX `MockTransport` per case passes only that exact JSON via stdin to the fresh local paper actor. The native callback independently reopens and matches the committed caller anchor before `ReceiverCore.propose`.
3. Inside native `propose`, the local synthetic issuer-liveness callback observes active. In the race arm the actual existing fault site `mandate.approval.before_commit` executes native `revoke()`. Native `commit` immediately rechecks `revoked_seq` inside its SQLite transaction; it returns a denial without adding an order record. “Approval” here is the name of a precommit scheduling site after preliminary checks, **not a human passkey approval**. No real authority was revoked.
4. `receipt.json` preserves the in-process exact request, scoped incarnation, original fingerprint, counters/site observations, native return and actual SDK result; it is not a signed broker receipt. An independent local custodian captures the closed physical bytes, scope and native head. `closed.mjs` uses the existing native ledger verifier and queries the whole disposable scope and exact request directly. Its read is not a reenactment of the transaction. The read-only `--ledger-only` route does not open `receipt.json` or credit its policy precheck or denial reason.
5. These are separate sources and clocks: real receiver flags at its recorded cut; fixed test-day quotes and local signed scopes; proof of local SDK reply only when the call is actually retained. The full-claim, 40-unit clean fills are paper records in two separate generations, not evidence of exchange fills. No claim of current real-world authority, aggregate multi-mandate capacity, semantic model judgment, exactly-once delivery, or permission to retry.

Evidence: [race return + cut](cases/race/review.json), [same race without call evidence](cases/race/ledger-only.json), [clean twin](cases/clean/review.json), [separate B](cases/other/review.json), [file pins](pins.txt). No product/default route edits.
