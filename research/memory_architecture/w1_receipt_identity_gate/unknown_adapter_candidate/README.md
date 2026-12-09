# Unknown outcome: typed, request-bound paper adapter candidate

**G0-P/G1 preparation only. No product change.** Sixteen hand-specified cases passed, with the same JSON in two fresh Python processes. All three comparison checks against native behavior passed. See `EXPECTED.sha256`, `expected.json`, `results.json`. The expectations were hashed before candidate implementation (same author, not independent signoff).

**What changed in the reference:** instead of converting every receiver failure to “nothing was placed,” preserve (1) one provably unsent transport attempt, (2) an attempt that may have applied, (3) a reply observed but not verified as settlement, and (4) an outcome without enough evidence. Block invalid inputs, mismatched enrollment, and hidden retries before any dispatch. Every outcome retains the reservation and has no ledger effect, including the unsent case. The candidate never actually calls a reservation or settlement API.

**What was executed:** the actual Python Receiver.propose, _req and _once against an in-process HTTPX MockTransport. The test blocks sockets / DNS and records the method, URL, JSON payload and client key of every attempted request. The candidate's fingerprint binds tenant, book, route, mandate, reservation, reservation generation, the exact synthetic command and client key; an altered book, quantity, key or reservation generation never dispatched. Only the core command is posted; the additional scope and reservation fields are local correlation context, **not server-echoed or authenticated**. A syntactically plausible fill stays an observation. The existing broker was run unchanged using the same lost-response fixture and matched the retained contradictory message exactly.

|What the contrary test measured|Why a direct conversion is wrong|
|---|---|
|Malformed JSON *after* a response: native exception carried outcome_unknown=False.|False is a default in some non-transport errors, not proof the command was never delivered.|
|Read timeout followed by a connect error under the native client's internal retry: two attempts used the same key, yet its final exception had outcome_unknown=False.|Final-attempt certainty does not erase an earlier unknown attempt. The candidate rejects a retries-enabled client and retains uncertainty across separate caller-initiated, single-attempt submissions. It does not initiate retries.|
|A real ReceiverPaperBroker's transient Reject on the same lost response still says “nothing was placed.”|Reason strings are not a fallback protocol. Mapping an already-reduced object yields insufficient_evidence; verified “not sent” cannot be recovered.|

**Can this be integrated?** A wrapper around the genuine Receiver.propose entry point can preserve the distinction **for a given enrolled command with individually observable attempts**. The fork proved that hook works with simulated transportation. A consumer of the existing broker's reduced result cannot reliably recover the distinction. Before using the hook to authorize *any* release: make enrollment and attempt/unresolved history durable and common to every caller; bind authenticated receiver + order incarnation/source revision to the actual reservation version atomically; define a verified reconciliation result, and test recovery/replay across real process boundaries. This candidate has none of those. Signatures, persistent outbox semantics, external confirmation, real transports, recovery, invoice and venue semantics were not tested. No authorization for live or native integration follows.

**Important premise:** “not sent” applies only to a single connection-failure attempt in this controlled transport path. A fresh candidate instance cannot know whether another process or a previous session dispatched the same key. Do not publish a command-level claim from this classification; retained reservation is intentional. No blanket guarantee is claimed for custom middleware, proxy semantics, arbitrary malformed objects or concurrent callers.

Run from this folder using installed local dependencies:
```sh
shasum -a 256 -c EXPECTED.sha256
../../../../.venv/bin/python -B check.py | cmp - results.json
```
