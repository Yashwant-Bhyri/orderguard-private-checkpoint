# Scoped required notice offered to the native OpenCode queue

A durable OrderGuard inbox notice says the consumer must not rely on an old required receipt. It does not mean a host admitted the notice, put it in a model request, or got an acknowledgment. This small opt-in host adapter adds **native queue admission** while preserving all of those boundaries.

The installed, exact binary (OpenCode 1.18.18, SHA-256 `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`) exposes these operations in its own `/doc`:

- `GET /global/health`, then `GET /api/session/{sessionID}` for the expected version and independently pinned session identity.
- `POST /api/session/{sessionID}/prompt` with an exact `msg_…` ID, one metadata-only text part, `delivery="queue"`, and **`resume=false`**. Never steer, resume, or invoke a provider.
- The resulting `session.next.prompt.admitted` on the native session's durable event stream is strictly earlier than `session.next.prompted`. A successful admission can leave the native message list empty. A silent peer SSE response is not evidence; the synthetic check examines its isolated durable queue directly.

Before any prompt offer, the adapter validates the out-of-band exact subscription and event, the private inbox binding, the native version, and the selected session's independently pinned ID/project/location/creation fields. The metadata-only notice is deterministic; it includes no source bytes, revised packet, command, file attachment, or permission to act. The same pending notice and session produce the same native message ID, allowing an explicit safe retry after lost response. Native 1.18.18 returns the same admitted event on an exact replay; a conflicting existing message ID is refused. An ambiguous POST response is **`DELIVERY_UNKNOWN`**, not success or a newly minted ID. The adapter never acknowledges the local notice.

## Host enrollment (synthetic, loopback only)

Retain hashes independently from all enrollment files. Compute `session_sha256` with `delivery.session_identity(native_get_result["data"])` against the selected native session during trusted setup. This JSON contains no API key or credential:

```json
{"schema":"og.memory-native-required-delivery.enrollment/v1",
 "subscription_sha256":"EXACT_SUBSCRIPTION_PIN","event_id":"EXACT_PENDING_EVENT_ID",
 "port":49372,"session_id":"ses_...","session_sha256":"EXACT_HOST_SESSION_PIN"}
```

```sh
python -B -m research.memory_native_required_delivery.cli offer \
  --enrollment HOST.json --enrollment-sha256 EXACT_HOST_ENROLLMENT_PIN \
  --subscription PRIVATE/reader.subscription.json --inbox PRIVATE/reader.inbox.sqlite
```

`HOST_ADMITTED` means the exact matching native queue receipt was returned. It is **not** a claim that the native session ran, that its model saw or understood the notice, that replacement evidence exists, or that a consumer acknowledged. `REFUSED` covers an invalid host binding or non-pending event. Lost/invalid native POST acknowledgment is `DELIVERY_UNKNOWN`; an operator can re-offer only the same independently approved request. Authority and prior receipt reuse are always false. Read fresh Memory separately on its enrolled read-only interface; acknowledge the local notice separately through the [required-context inbox](../memory_required_context/README.md).

The runtime connection is a direct numeric IPv4 loopback HTTP client with no proxy, redirects, auth or outside destination. Run it only against a privately controlled, disposable local server under the kernel policy demonstrated below. Loopback and metadata pinning are not process attestation or protection from a hostile local user. Local inbox state is checked again before POST; no atomic scope lease or transaction spans OrderGuard and OpenCode. There is no external networking, cross-team routing, automatic wake/retry, hosted model, execution, production security control, or changed runtime default here.

## Reproduce the native gate

```sh
/path/to/pinned/python -B -m research.memory_native_required_delivery.verify \
  --binary /opt/homebrew/bin/opencode --port 49372
```

The runner pins the native binary, starts disposable pure OpenCode with a fresh credential-free HOME, and gives the whole fixture subprocess only its exact loopback port and disposable writable directory. Kernel probes confirm an adjacent loopback port and a TEST-NET destination are denied. The fixture seeds one real durable required notice directly (the joined source-to-notice workflow is a separate check), refuses wrong pins/events/session, and observes one exact native admission. After restarting OpenCode, the same request returns the same message ID and admission sequence. The joined native SSE and the **disposable-only** queue/event tables verify one queued admission, no promotion, and no second-session event. The local notice remains pending until a separate explicit acknowledgment, after which a new offer is refused. No provider or model invocation occurs in this gate.
