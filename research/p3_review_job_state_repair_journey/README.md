# Independent replay of the narrow historical-C1 repair

**Pass on the unchanged frozen synthetic oracle.** Candidate `78c083c08f4aa940146adf1a1ccf8bbc2429e81b`, sole author parent `fae6494a6060739bab952502fe0b76da95670df9`. The [earlier independent failure](../p3_review_job_state_journey/observed.json) remains byte-identical at SHA-256 `5a2ac9e6159274d73a738cffc2e2777bf8a9002bccac45c52b7534ed148d063c`. This separate [capture](observed.json) independently checks the exact repair source, original fixture and audit file hashes before replay. Neither the candidate's own fixture nor any previous unrelated test was run. The five author repair files were matched against their pinned Git blobs before execution.

- Both genuine exact C1 notices still carry the original `SUPERSEDED_REQUIRED_DEPENDENCY` reason and pending state. Both now yield `HISTORICAL_PENDING`, zero reopen or job writes. Each audited invocation used one stock inbox inventory read and three read-only SQLite opens; it did not perform a fresh current proof read.
- Exact C2 completion is `DUPLICATE_COMPLETED`; same-sequence unverified head B remains `WITHHELD_UNVERIFIED` with no stock or job read/write, not a duplicate.
- Genuine C3 still has a stock-verified aligned required closure and prefix including C2. First presentation is `REOPENED_PENDING` with one pending entry in the **existing** job. Exact repeat is `DUPLICATE_PENDING`, preserving bytes. The older completion and sibling are immutable.
- Six actual presentations, seven separate fresh job inventories and four separate fresh stock inbox calls. The audited presentations made five stock inbox calls, two fresh current calls, fourteen read-only SQLite opens and one writable open to the disposable job database only. Five no-op presentations left that DB byte-identical. Exact original pending inbox rows, sibling, completion receipts and non-job fixture bytes/identities/mode/mtime did not change.

## Reproduce

Use the published independent review base with the exact author repair overlay and this separate review directory; macOS with the established fixture Python/MCP environment:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.p3_review_job_state_repair_journey.runner > "$out"
cmp "$out" research/p3_review_job_state_repair_journey/observed.json
```

The historical repair is limited to an exact enrolled older notice whose real stock prefix recomputes this supersession reason inside the completed C2 history. It does not promote a reason string to trusted evidence. This reviewer ran only the frozen authentic case and the exact-head controls, not the author's separate spurious-reason case. Same-history and head evidence are bounded to the sampled synthetic layout. Read verification and the disposable job write are sequential, not an atomic cross-store check. No observer inbox ACK, publisher writes, transport, host/model receipt, native/default adoption, or action authority.
