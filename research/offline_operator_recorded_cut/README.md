# Initial recorded-cut snapshot copy (opt-in synthetic)

This display-only adapter follows
[P1's recorded-cut finding](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7635032861).
It privately instantiates the exact accepted
[`81a393c1` mixed pane](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/81a393c1667a3b3a07d7616e77d2a82251c2953c/research/offline_operator_deadline/mixed_pane_cutoff.mjs).
Its observations and owner timing ports are unchanged. It doesn't
accept an external sink, reader, arbitrary row bundle, or boolean
claim of verification. Before acceptance, no verified group exists
for the reader to relabel.

Only the expected four-row group from that owned, already admitted
publication gets the fixed first line:

> Verified at the recorded cut. Current status not checked.

The other three frozen row records (cut and two literal spans) are
retained exactly, including any punctuation or words in quote text.
This label is never an alternate wire headline, extra wire field,
stock frontier check, proof that the displayed values remain current,
or authorization to act. The recorded-cut meaning is limited to the
injected observation and validated snapshot in this synthetic fixture.
An independently validated lag remains one fixed unavailable paragraph
with no cut, quote, receipt or proof. Unknown continuity never creates
lag. Empty and explicitly detached panes remain distinct.

The reader supplies a fixed copy of the initial admitted snapshot. It
does not create a new generation, mutate the accepted view, refresh
the original record, alter prior receipts, or implement retirement of
an already displayed card. No DOM, live source, host, MCP, physical
PREP, RUN, or native integration is implemented or tested.

```sh
node --test research/offline_operator_recorded_cut/initial_copy.test.mjs
```
