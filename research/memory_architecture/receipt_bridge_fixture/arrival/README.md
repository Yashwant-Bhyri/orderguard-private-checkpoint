# A receiver actually got the bytes. Did the ledger get the receipt?

**Finding:** these are different facts. The first receipt bridge tested a producer dying *before* the synthetic sink ran. This follow-up tests the opposite window: a separate local process receives 72 exact bytes, flushes the bytes and a signed receipt to disk, then the producer terminates abruptly before that receipt can be imported. The original bridge and its report stay unchanged.

From this directory run `python3 -B verify_arrival.py`; compare `python3 -B verify_arrival.py | cmp - evidence.json`. A nonzero program exit indicates a failed gate. The fixture uses an ephemeral random HMAC key, no real credentials, only short-lived local processes and disposable files/databases. Three fresh runs with independently generated keys produced identical reports. An additional re-run reproduced the original independent bridge's evidence file.

Controlled observations:

- On reopening the candidate database, all four recorded sends were unconfirmed, even though the receiver's wire file for the primary send existed, matched the archived bytes, and a valid ACK was waiting in a separate spool. No attempt claimed human reading.
- Seven malformed or wrongly correlated ACKs were rejected, including attempts to rebind a good signature to a retry, a different packet with identical bytes, and another book with identical packet ID, attempt ID and key. A properly signed unknown attempt, wrong digest or wrong endpoint also failed. All four publicly readable attempt histories were compared after every rejection.
- Importing the actual spooled ACK created precisely one new commit (8, after send 7): only book A's primary attempt changed to delivery-confirmed. Re-importing did not add or replace an event; the next capture was commit 9. Unknown human readership remained unknown.
- A second receiving process legitimately signed a request after its wire bytes were shortened by one byte. Its actual-sink evidence was present and authentic to the test fixture, but the digest did not match the original packet: the ledger correctly remained unconfirmed.

**Limits:** synthetic process-level stop after file flush, not power-loss/disk durability, network delivery, real model invocation, human reading, exchange acceptance, or native OpenCode. This delivery-only fixture intentionally uses opaque bytes rather than claiming source-provenance verification; the separate first fixture covers ordered source IDs/selection. Test HMAC trust is deliberately local and shared between books to stress signed scope binding; not a deployable receiver trust design.
