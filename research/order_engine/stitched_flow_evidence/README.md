# Comparable paper-replay receipt

This is a **read-only consumer** of a single closed paper rehearsal and its independent observer, not another receiver, model, transport or scoring of earlier detached fixtures. The [predeclared acceptance contract](CONTRACT.md) fixes seven questions. Each gets pass, fail or not measured; omitted evidence is never good news.

- `core_refs.py` verifies three frozen capture digests, checks exact common-original and receiver bindings in memory, then emits **only redacted** facts. In particular it labels one attempt as measured **in the send method**, not necessarily across all possible channels or restarts. A missing owner-delivery fact is not a zero send counter.
- `receipt.py` prints 0 of 7 measured if invoked without evidence. With `observation.json --sha256 <independently recorded digest>` it reads a single typed observer feed. Pointers address facts in that document, never fetch files or URLs. Its optional whole-rehearsal counters stay null absent a bounded observation. A source verdict claiming a pass cannot make a missing counter present. Exit 0 = every frozen stage reported pass, 1 = measured failure, 2 = missing coverage or invalid input.
- `test_receipt.py` checks the reporting semantics using **only structural in-memory controls**; those tests do not count as economic or recovery results.

```sh
python3 -B research/order_engine/stitched_flow_evidence/core_refs.py
python3 -B -m unittest discover -s research/order_engine/stitched_flow_evidence -v
```

No new economic action, receiver process, payment, draft dispatch or notification is run by these commands. A source SHA detects byte changes; it does not authenticate a third party or prove that an external trading venue delivered anything.

## Independent stitched observation (frozen)

```sh
python3 -B research/order_engine/stitched_flow_evidence/read_independent.py
```
[The receipt](observed.json) consumes only the [independent observer's published run](../paper_same_receiver_acceptance_v1/witness.json), SHA-256 `d9431fbb5ab58678b5fb0cb897a908f622d910e277faf8b190f58ba3afe16170`. Its processes/receiver belong to a **separate invocation** than the original core capture consumed by `core_refs.py`. Never merge the two histories. The normalizer's `evidence` pointers address fields of the transient normalized observer document, also included in the published receipt as `evidence_observations`.

**3 pass, 1 failed condition, 3 not measured** under the seven frozen stages. Persistence before handoff, fresh scoped lookup and the paper read are supported. The exact original had one observed sending-method call and one native entrance. The native receiver faulted after committing; the caller got an unconfirmed result and exited normally, so this **does not pass** the stronger caller-crash condition. One intervening unreadable-source lookup correctly remained unknown; the other read showed local HELD. Neither receiver nor caller bytes changed across the recovery reads. The independent entrance hook was installed **only during the original send**. Neither a global attempted-send count, a later attempted-resend count, nor an owner-send count can be manufactured from a constant, unchanged paper state or an absent acknowledgment. That boundary explains the three unmeasured conditions, not three additional observed software failures. No timing/latency or external delivery claim.
