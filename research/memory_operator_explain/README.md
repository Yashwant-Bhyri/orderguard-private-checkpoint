# Why did this book's normal Memory read stop?

This opt-in **host operator** command inspects the existing #20 physical layout. It is not an MCP tool. Run it against the same enrolled layout and **independently retained** host pin that the normal reader uses. Do not compute a new pin from whatever happens to be on disk.

    python -B -m research.memory_operator_explain.inspect_layout \
      --layout ROOT/layout.json --layout-sha256 TRUSTED_LAYOUT_PIN --shard BOOK_ROUTE

| Status | What the operator knows |
|---|---|
| PHYSICAL_ROUTES_MATCH (exit 0) | The enrolled physical identities match. This did not check publication, the current decision or the evidence: use the normal read for those. |
| SELECTED_WRITER_DISPLACED (exit 2) | This book's enrolled writer is missing or is not the same file. Even a byte-for-byte copy is not automatically an enrolled writer. The normal reader withholds; no replacement has been accepted. |
| OTHER_WRITER_DISPLACED (exit 2) | Your requested book's writer still matches. A **different** enrolled writer in the shared layout is missing or no longer the pinned file. That is enough for the normal reader to withhold your book too. **Your book's evidence was not checked for freshness.** |
| GLOBAL_OR_UNCLASSIFIED (exit 2) | The diagnostic could not isolate one enrolled writer: for example, the trusted manifest does not match, the route is unknown, more than one writer changed, or a role is ambiguous. Treat the reason as unknown. Do not re-pin or assume any book is safe. |

The CLI returns only the schema, status and two false flags (evidence verified, action authorized); it does not name another book, echo paths, read evidence, write to the workspace, repair anything or authorize action. Its Python bridge returns additional host-private layout metadata for independent downstream checks; never expose that metadata as a tool response. Scope: synthetic, trusted, quiescent local POSIX storage. One filesystem traversal is not an atomic snapshot or a guarantee under concurrent replacement. No live migration, automatic re-enrollment or stock behavior changes.

## Reproduce the author smoke

Use an MCP-enabled Python and the operator source at `f5f2149658b0d03a0744b11f0784250c69ac53bc` plus this directory. From the checkout:

    out=$(mktemp)
    python -B -m research.memory_operator_explain.verify > "$out" &&
        cmp "$out" research/memory_operator_explain/observed.json

The synthetic run checks 19 actual CLI subprocesses in 10 phases, including an absent writer, a new file with the same bytes, multiple changes, wrong pin, changed lock/enrollment and original-file recovery. The harness mutates only its disposable test inputs between phases; it checks that fixture bytes, file identities and modification metadata did not change during each group of diagnostic calls. This is an operator-classification test, not a test that the other book can continue serving or that a real outage was diagnosed.
