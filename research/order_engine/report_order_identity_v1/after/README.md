# Operator read: which order did the report mean?

The paper receiver returned two same-symbol buys. **A-71 filled; A-72 is held.** Before the change, a true report about A-71 was rejected using A-72 as evidence. With the actual updated pre-send checker, “Order paper-A-71 for SYN filled” is supported by A-71 alone. Change only its ID to A-72 and the report is contradicted by A-72 alone. The distinction also works for “held for review” and when the false fill sentence names only A-72, without the symbol.

“The SYN order filled” with both present is **unverified**; so is a request naming absent A-73. “At least one filled” has a witness in A-71; “all filled” has a counterexample in A-72. A return containing **only** the filled row does not establish all filled, and one containing **only** the held row does not disprove at least one fill. Both unsupported global judgments stay unverified.

**Operator action:** read the claim-level status, source and named evidence ID together. A supported label here means the returned scoped paper record supports these words, not that an exchange executed anything or anyone received a message. An overall OK with no explicit support still isn't verification.

Repeated the original paper snapshot in both row orders through the public Python MCP tool, not an alternate parser. The receiver transport was injected, the checker ran with OS file writes and network denied, the draft wasn't finalized or sent, and only snapshots were requested. This is a bounded deterministic phrase/identity test, not a human-language benchmark or proof of complete account history.

- [Immutable before capture](../observed.json)
- [Independent after capture: exact identity, ambiguity, quantifiers, forward and reverse](observed.json)
- [Additional controls: held interpretation and explicitly incomplete populations](additional.json)

Replay from this folder on the Mac:
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' ../../../../.venv/bin/python -B check.py
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' ../../../../.venv/bin/python -B more.py
```
