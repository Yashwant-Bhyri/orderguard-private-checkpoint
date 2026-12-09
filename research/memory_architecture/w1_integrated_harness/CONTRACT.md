# og-sim-v0 • frozen synthetic integration wire

UTF-8 JSONL, one object/reply per nonempty line. Each input has `v:"og-sim-v0"`, `op`, `seq` (contiguous positive integer, tape-global, starts at 1), `tenant`, `book`. Books may interleave; a scope begins and ends once. IDs are scoped to `(tenant,book)`. Extra or duplicate keys, unknown version or malformed rows abort the tape. All numeric inputs are nonnegative integers (bool is not an integer). Amounts in integer cents, times in milliseconds. Test fixture sources, not signed venue data.

|op|additional fields|
|---|---|
|begin|`cap_cents`, `position_cents`, with position ≤ cap|
|event|`id`, `kind=authority`, `active` (bool); OR `kind=quote`, `price_cents`, `asof_ms`, `max_age_ms`; OR `kind=note`, `text`; OR `kind=receipt`, `request_id`, `state` (`partial/filled/canceled/unknown`), `cumulative_units`|
|decision|`request_id`, `units` (>0), `now_ms`; optional `read_cut` (default `seq-1`), `adapter` (`propose` or `abstain`, default `propose`)|
|end|no additional fields|

Every response identifies row + scope + `status` + `reason`. A decision emits a paper-only `verdict` (`ALLOW/REFUSE/HOLD`), post-operation `position_cents`, `reserved_cents`, `projected_cents` (=position+reserved), pre-admission `proposed_cents` when computable, `packet_sha256`, `evidence_ids`, `phases`. Same-ID same-payload repeats are idempotent (the `replayed` decision is a historical label, never dispatch authority). Conflicting evidence IDs freeze the scope. A decision with stale/future cut, missing evidence, zero/future/stale quote, adapter abstention or a frozen scope returns HOLD; explicit inactive authority or spend above cap returns REFUSE. A decision on a nonexistent/closed scope never admits. Capacity equality can pass. Receipts accumulate fill units at the **stamped admission price**. Partial moves cents from reserve to position; filled closes at original full units; cancellation releases only remaining reserve; unknown is unverified and can never release reserve or change position. Disjoint scope controls may have identical external IDs. Notes are not authority. Positive quote freshness inclusive at exactly max_age. No live actions; no cross-asset market-risk or regulatory conclusions.
