# Inert final publication boundary

Run only this new test group:

```sh
node --test research/offline_operator_deadline/final_publication.test.mjs
```

`createInertFinalPublication` separates the timer owner, the trusted
candidate verifier, an independent cleanup observer, and a read-only view.
Only the trusted verifier can bind a candidate. It supplies an exact
immutable synthetic projection string (at most 8,192 UTF-16 code units)
and a confirmed continuity observation for the exact active attempt.
Unknown or withdrawn continuity makes that attempt ineligible to publish.
The projection's provenance, bytes, and meaning must be verified outside
this model. Neither a child nor the public operator may hold the verifier
or cleanup ports. These JavaScript identity tokens are local and not
portable to another process or after restart.

The final publish requires that exact attempt/proof pair and the
queue-inclusive owner deadline, with all enrolled stages complete. The
view is already copied into owned, frozen memory before the final owner
clock sample. That timing check and transition to the new view are in
one synchronous turn, with no external callbacks or yield between them.
A reentrant call from the injected clock cannot change a port's state;
a reader at that time observes the old committed view. At or past the
cutoff, a late result changes neither the view nor the commit count even
if an earlier child completion was timely.

Later wiring must not treat a third-party sink, readback, or render
callback as atomic with this check just because it is synchronous.
The held old view is cleared at a separately admitted next acceptance,
never from an incoming candidate, and only after complete cleanup
was independently observed for the prior case. Same-case retries are
still forbidden within this owner. This is a fake-clock, in-memory
composition, not display, durable custody, process supervision,
sealed readiness, cold start, or runtime authority.
