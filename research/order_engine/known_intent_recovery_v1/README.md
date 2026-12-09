# What can we recover when a reply was lost?

From the Bud checkout on the Mac:

```sh
D=research/order_engine/known_intent_recovery_v1
.venv/bin/python -B "$D/recover.py" known --brief
.venv/bin/python -B "$D/recover.py" no-caller-evidence --brief
.venv/bin/python -B "$D/recover.py" native-mismatch --brief
```

In the first case the original paper request is *held at local commit 1*, with **$400 reserved there**. The lookup does not establish that the sender got a reply, what happened at a venue, a quantity still working, or today's book. In the second case we have plausible terms and an uncertain SDK result but no enrolled caller handoff: not even a lookup. In the third, a different fictional caller history did preserve its 39-unit intent under the same key; the native reader saw a material mismatch and disclosed **no order economics**. Nothing is resent, released or marked rejected.

## What's new at the handoff

* The actual `OrderRouter → ReceiverPaperBroker → OutcomeUnconfirmed` path produced the two saved caller packets with an injected losing-reply double. It performs no transport, and did **not** create or receive a response from the historical native fixture. The two packets are mutually exclusive counterfactual examples; they are not retries, an event stream, or proof of a real incident. `capture_fixture.py` only prints these test inputs. The recovery command never imports or runs it.
* The operator passes a typed result, an exact original tenant/book/mandate/client key, receiver epoch, and material fields plus a separately enrolled caller-receipt alias. The small fixed registry binds exact bytes only for these authored synthetic examples. This is a substitute for a durable caller source **for testing only**; caller-provided hashes, unregistered files, absence of rows and the receiver snapshot itself cannot establish what the caller sent.
* The SDK fingerprint is rechecked using the SDK's calculation on its supported normalized fields. The original scoped fields then go into the actual pinned, read-only native shadow entry point. Native `actionHashOf` validates its own stored row and material terms. Hash formats are never compared, guessed or treated as interchangeable. A failure at any earlier check does not invoke the native reader. The narrower example contract requires a normalized symbol, exactly the supported request fields, and the exact saved prior result. No alias searches or enumeration.
* The caller ordinal belongs only to the example caller's stream. Native sequence and head hash belong to the independently pinned closed snapshot: they are not a shared timestamp, receipt of delivery or proof it is the latest book. A scoped local observation never authorizes resubmission or a balance release.

`recover.py stdin` accepts one JSON object with `result`, `original`, and `caller_receipt`; for example `result` and `original` are the two like-named fields of `fixture/known40.json`, and its receipt alias is `known40`. It opens no caller-specified files or URLs. The `known` case prints full JSON by default. The named CLI also exposes `wrong-payload` (a tampered original, refused before lookup) and `no-binding`.

## Verification and boundary

```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
  .venv/bin/python -B research/order_engine/known_intent_recovery_v1/check.py
```

This counts actual reader invocations, compares fresh public CLI outputs for eight cases, checks the physical SQLite bytes before and after, and reproduces both original caller packets through the offline SDK. The native data source is the existing sealed [paper lifecycle fixture](../../memory_architecture/w1_paper_order_lifecycle/README.md). This path only inspects one known enrolled incident. It does not enumerate all lost attempts, handle arbitrary epochs, create a journal, or claim recovery after a real remote transaction.

**Next decision:** identify a single durable owner for a *pre-send* claim on the SDK route. It must durably record caller/tenant/book/receiver epoch, stable key, canonical original material command, protocol version and unresolved phase, with multiprocess compare/uniqueness before any dispatch. Missing storage, an unknown generation, an incomplete restore or a crash between claim and send must leave the intent unresolved, never infer non-delivery or retry permission. Consumers must be able to enumerate unresolved claims at a verified frontier after restart. The existing [source audit](../caller_binding_options/README.md) rules out blindly reusing the accountability file or a different adapter's outbox. **No such owner was added here.**
