# After: status unavailable is not order rejected

The actual public JS SDK and actual packaged MCP JSON-RPC `order_status` entrypoint returned the same typed result on all thirteen independently exercised fixture inputs. Each valid original identity caused one injected snapshot GET; the three invalid/missing-identity inputs (absent, blank, numeric) caused **zero** GETs in both paths.

| Input | Previous published read | Patched public SDK and MCP response |
|---|---|---|
| Field `orders` absent | `not_found` | `read: unavailable`, `reason: orders_list_unavailable`, filled quantity null |
| Represented empty array | Same `not_found` | `unavailable / no_match_in_returned_orders`, listed count **0**, filled quantity **null** |
| Matching row lacks a status | A successful-looking record without a status field | `unavailable / order_status_unrepresented`, filled quantity null |
| GET fails | Raised read error in client | `unavailable / snapshot_read_failed`, filled quantity null; no false order rejection or no-send advice |
| Matching paper fill of two | `filled`, quantity 2 | `reported_paper_state / filled`, two reported filled units |
| Acceptance but no quantity of fills in row | No filled-quantity field | `reported_paper_state / accepted`, filled quantity **null** |

A separate known other-order row produced a listed count of one but no match. Duplicate identities, a flagged partial snapshot, and explicit integrity failure were all unavailable. Every result, even the positive control, said `scopeCompleteness: not_established` and `mayResubmit: false`. A count of zero is the number of **rows listed in this snapshot**, not zero executed, a flat book, proof an original never existed, or any right to issue another order. Positive controls describe a local paper source only.

**Reproduction:** from the parent directory run `node after/accept.mjs`. On the test Mac it was also run with `/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' node after/accept.mjs`. [New wire results](observed.json) · [unchanged pre-fix output](../observed.json). The supplied stdio input is one `tools/call(order_status)` line per fresh executable with stdin then closed; only HTTP transport is substituted. No port, real network, real accounts/orders, provider, database writes, or submissions. The before digest is asserted on every run. Historical `../witness.mjs` describes the old code contract and is not the current regression oracle.
