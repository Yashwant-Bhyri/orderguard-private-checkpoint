# Synthetic display-owner retirement

This opt-in composition on P3's `b5966c86` calls both the pinned recorded-cut
pane and the unchanged P3 retirement overlay. It hydrates three exact source
blobs from `62a21c886fb5eb60c7da755482fe7c865a89c974`: `initial_copy.mjs`,
`mixed_pane_cutoff.mjs` and `deadline.mjs`. The pre-existing pane join uses the
`645fab7cf140a1cd6a20382de7f3ae9af4c97ece` display seam through its unchanged
`public_publish.mjs` blob `4c50a22945612361e2e4577997acf1d51bd14298`. No history
merge, source modifications or default wiring.

Trusted setup enrolls expected scope/dependency facts separately from rendered
rows and supplies the synthetic clock and modeled observation roles. The public
rows alone cannot establish the private occurrence, pointer, or head binding.
Only an exact pane-owned release that clears its deadline and exact row checks
can seed the overlay; even a genuine admitted release that disagrees with its
private binding does not paint. The new owner generates admission ordering and
keeps the exact P3 handle private. The observer role supplies scoped synthetic
facts over the owner-held admission; it is not an authentication or stock
currentness mechanism.

The owner gives a controlled synchronous sink its current confirmed frame.
The sink confirms via callback receipt **and independent readback**. Retirement
must clear old rows and then commit the neutral notice; an unconfirmed clear
locks the display owner and yields no authorized readable frame. This does not
prove a dishonest, disconnected, or physical sink cleared. On mount replacement,
the prior sink clears first; the owner rematerializes only the current authorized
rows under the new mount. `deliver` accepts the exact current owner frame and
current mount only, never a deserialized payload or renderer-supplied revision.
Do not place cached payloads outside this seam where they could render directly.
Only a fresh privately admitted case can publish new verified rows; an old case
cannot revoke or supersede the currently admitted case.

Run only the synthetic composed tests:

```sh
node --test research/offline_operator_owner_retirement/owner_retirement.test.mjs
```

No browser, real renderer, host, stock, protected reopening, PREP/RUN, workflow
action, or foreign child is exercised. Observer provenance, independent same-
generation DOM withdrawal and restore/first-frame behavior on a qualified
sandboxed browser remain separate.
