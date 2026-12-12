# Private quote bytes and public-display repertoire

[P1’s byte-range handoff][p1] is an exact-source finding, not a run. This
optional research fixture calls only the pure recipient `decide` and pure
terminal `terminal_result` retained byte-identically from stock-source
revision [15dbad49][stock]. It creates an in-memory stand-in for a same-run
capture; the synthetic ticket, pid, byte counters, and isolation assertion
are not observed facts. It opens no evidence files, launches nothing, and
does not change the launcher, display policy, or operator wording.

| Exact synthetic input | Private check | Public projection or classification |
| --- | --- | --- |
| `12 L` after a multibyte source prefix | Exact UTF-8 source/span hashes and byte range | Literal ASCII quote passes without changing bytes or offsets. |
| `12 L` with U+202F at its independently enrolled byte range | Same checks pass; exact non-ASCII evidence stays private | Pinned terminal returns `TERMINAL_RESULT_UNVERIFIED`; no public card is emitted by the projection. In the stock launcher's **source**, this maps to an execution-stage launch failure, not publication lag or a wrong-scope refusal. No launcher was run here. |
| A proof-free unavailable view | No current proof | Public unavailable text is not cause attribution. The model only labels it synthetic lag given a separately supplied same-run, same-scope, later-writer / earlier-published-prefix witness and explicit null current receipt. |

A bad scope, source digest, span or byte range is a separate private
verification failure. Other reasons for terminal refusal stay generic.
The fixture cannot authenticate the offered enrollment, actual wire,
publication history, scope, installed runtime, protected custody or
currentness. Classifications grant no reads or operational authority.

```sh
python3 -B -m unittest -v research.offline_operator_package_inventory.test_quote_projection_model
```

[p1]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7640047901
[stock]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/15dbad49a31a1818f0dd50270926aa598c106f3f
