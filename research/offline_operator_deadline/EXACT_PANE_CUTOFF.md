# Exact in-memory lag pane under the owner cutoff (opt-in research)

```sh
node --test research/offline_operator_deadline/exact_pane_cutoff.test.mjs
```

Base `416db17d` keeps its separate foreign experiment. The
[`93dfa9d8` pane](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/93dfa9d8c65b825f391784b24f83e74c78d04230/research/offline_operator_status/pane_join.mjs)
is carried byte-for-byte. Its existing typed status parser and verified
seam dependencies are unchanged. The overlay exposes only lag, not
the pane's verified, foreign, operational failure, or timeout ports.

The exact accepted pane join receives its real stock-lane wrapper, lag
witness and separate stock closure observations; it verifies and
reads back its fixed status through a **private** instance of the accepted
copied-memory pane. This private write and readback do not reach the
visible reader. Only the exact resulting literal lag paragraph can be
staged, and it is bound to the same owner timing attempt and pane
generation. Staging never starts work or clears or detaches the reader.

The reader returns the owned, frozen rows; it is not a writer/observer
callback supplied by the caller. The copy, exact local proof, and next
snapshot all exist before the final owner's clock sample. One timely
commit immediately exposes the prepared one-row snapshot; no sink,
pane write/readback, renderer, or callback runs after that check.
An exact cutoff of 200 accepts at 199; at 200 and 201 even a previously
staged valid candidate makes zero visible changes. During a clock
callback the reader sees the prior stable snapshot; changing ports
cannot reenter. Trusted port observations are serialized, and the
pre-exposure withhold operation invalidates a staged observation.

A separately admitted successor clears the previous display; only an
explicit exact-generation owner instruction can cancel or dispose a
view. Dispose detaches this instance permanently. Cancel, dispose and
a refused callback are not cleanup proof. The independent terminal
cleanup port is necessary for a successor (never for the same case);
no late callback can begin, clear, paint or detach that successor.
Already-published evidence retirement on source change is a separate
contract, not modeled by these explicit lifecycle actions.

This does not join the verified or foreign lanes or attest physical
publication, clock portability, process lifecycle, authorization, host
readiness or browser behavior. It starts no launcher or stock work.
