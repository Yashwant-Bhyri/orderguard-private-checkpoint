# Typed nonverified status in one synthetic memory pane

Source base `06cef628b914f706c3f961056b6e19d349d618c3`; follows
[P2's typed routing recommendation](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7626493139).
This local model composes the two unchanged accepted sources with one
memory-only sink. The prior verified card is admitted and consumed through
`createPublicPublishSeam`, not seeded by arbitrary text. Nonverified output
comes only from `createNonverifiedPresentation`'s one-use typed take, never
from a caller-provided paragraph, direct wrapper bytes, or callback success.

The owner keeps both render sources and the sink writer private. Wrapper,
stock-closure/lag, recipient and foreign-closure observations are separate
ports on the exact opaque display handle. A generation switch clears the
pane, and cancel or stale handles cannot commit into a later selection.
Those scope choices are modeled display operations, not process lifecycle
or authority. Synthetic references represent distinct trusted roles; they
do not authenticate a real observer.

The memory sink stores copied node-shaped records. A separate read-only
port reads the stored records after each write; exact tag and text, cardinality
and absence of extra fields are checked. Failed/ambiguous readback withholds
the pane and blocks further presentation without retry. There is no actual
DOM, browser, paint, production sink, native or stock process, or operating
authority. The accepted verified-only pane, nonverified module, and defaults
are unchanged.

Only the new composition vectors:

```sh
node --test --test-isolation=none research/offline_operator_status/test_pane_join.mjs
```
