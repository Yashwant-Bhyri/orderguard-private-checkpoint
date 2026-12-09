# Review an enrolled paper ticket by scope and alias

From the Bud checkout:

```sh
python3 -B research/memory_architecture/w1_scoped_paper_ticket_review/ticket.py T/A release-check
python3 -B research/memory_architecture/w1_scoped_paper_ticket_review/ticket.py T/B fill-check
```

- **T/A / OGT-01** (aliases `release-check`, `O1`): actual $600 local paper hold, now cancelled. At the later cutoff, operations reported an exact match; reviewer says the internal ticket is ready to close. With `--as-known earlier`, no match had been recorded; ask operations.
- **T/B / OGT-02** (aliases `fill-check`, `O2`): a distinct $400 local paper fill. The corrected desk reference changed from BK-10 to BK-19, but even the corrected note explicitly records **UNMATCHED**. Keep this internal ticket open and ask operations.
- **Unknown or wrong scope:** `... ticket.py T/A fill-check` exits 2 with no paper record, amount or finding. Failures do not silently become a refused native request or zero exposure. Add `--json` for linkable evidence IDs, hashes, UTF-8 span offsets, original/current native evidence and explicit no-effect flags.

The scoped **ticket** aliases O1 and O2 are not global order IDs: the two genuine native fixture ledgers independently use the same client order string O1. The review resolves its scope and order incarnation, never joins by bare order ID. There is no user-supplied path, model callback or writable native route. It loads a pinned, local, fixture-only registry and fixed admissible native artifact locations; verifies every selected file, local scope association and direct native action hash; then invokes the real native paper shadow and pinned Memory evidence-reader CLI. This is local inspectability, not tenant authentication for a deployed multi-user service.

## Why a later correction cannot close a ticket on its own

The byte-proven source span itself contains a strictly shaped fixture desk finding: `MATCHED` or `UNMATCHED` plus actual scoped order identity, request, action hash, native creation event, observed native head, ticket and desk reference. The resolver checks them against the enrolled binding and the real native observation, requires the catalog/evidence span to resolve, and parses the exact typed literal. **Only** a valid `MATCHED` finding after those checks recommends closing; a verified `UNMATCHED` finding recommends asking operations. Unknown or mismatched data is unavailable. No natural-language keyword matching, revision-ID decision, real-owner signature or learned model is claimed. Both latest fixtures have revision r2 but give opposite answers. Native status is observed at the closed ledger head and must not be misrepresented as native history at the Memory cutoff.

[Six selected CLI outcomes](observed.json) are enough to reproduce the main decision, the legitimate subsequent unmatched correction and two no-disclosure controls. `enroll_fixtures.py` is an offline authoring utility for a NEW local fixture directory only; the read-only ticket command does not invoke it. Nothing closes a ticket, sends a message, places a trade or advances a real authority generation. This increment leaves the original one-story command untouched.
