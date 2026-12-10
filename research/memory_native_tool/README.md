# Read-only MCP boundary for source-backed Memory

An explicit synthetic development entry point for #17's source-backed SQLite store. This is **not** a change to stock OrderGuard MCP, the native host, deployment defaults, or trading authority. It exposes exactly one stdio MCP tool, `read_src_memory_current`, with an empty argument object. It never creates a database or records a receipt; the host observes the bytes it actually receives.

Run from a repository checkout with Python and the existing MCP SDK (verified with MCP 1.30.0):

    python -B -m research.memory_native_tool.server --db /synthetic/writer.sqlite \
      --enrollment /synthetic/enrollment.json --enrollment-sha256 <sha256> \
      --publication /synthetic/publication.json

The launcher is the local trust boundary. Independently enroll this request, exact request file hash, and approved publication frontiers before using the tool:

- Enrollment format: `schema: "og.memory-native-tool.enrollment/v1"`, `scope: {tenant,book,generation}`, `producer`, `effective_tick`, `roots` (list of decision IDs), `query`, `byte_budget`, `optional_limit`, and `publications` (list of at most 64 distinct-sequence `{committed_seq,head_sha256}` objects). The byte limit budgets the inner #17 evidence packet, not MCP transport framing or the separate status envelope.
- Publication format: `schema: "og.memory-native-tool.publication/v1"`, `enrollment_sha256` (the pinned exact enrollment digest), `committed_seq` and `head_sha256`. A trusted synthetic runner atomically replaces this small file using an already enrolled frontier. The model neither supplies it nor chooses the producer, scope/generation, roots, effective time or known cut. An invalid enrollment refuses startup; an absent or invalid publication withholds, not an old packet fallback.
- The reader opens the existing DELETE-journal SQLite writer with `mode=ro` plus `query_only`. It matches the stored producer and then compares publication with the latest scoped sequence and head inside **the same SQLite snapshot** as the actual route. An independently enrolled older matching prefix means `PUBLICATION_LAG`; an ahead/different frontier means `PUBLICATION_MISMATCH`. Both return no evidence. A matching publication routes through the same graph, source verification and exact packet budget as #17. This is current at the observed read snapshot, not a freshness lease against later writes.
- The response is one canonical UTF-8 text content item (no newline), `{schema:"og.memory-native-tool.read/v1",status,authorizes_action:false,packet}`. The packet is the exact nested #17 output if the publication matches, even on #17's no-evidence statuses; it is null if the tool couldn't establish the writer/publication boundary. There are no order actions, external calls, authority or silent fallback.

The hash anchors the fixture enrollment selected by the launcher. It is not a producer signature, identity check, ownership of OS files, or real-world authorization. A process controlling the launcher or data paths can select inputs. Live authorization, broader database engines, WAL recovery, parallel consumers and handoff/retention semantics aren't implied. Use a separate disposable source with no keys or private records, and deny network and writes to the fixture directory in the actual MCP subprocess.

## Functional boundary check

    python -B -m research.memory_native_tool.verify

The macOS check launches the real SDK stdio server under a kernel sandbox, verifies the single no-argument tool, and runs one producer update sequence: exact second literal 25, no packet at an ahead/lag/unapproved publication, exact corrected 15, then withdrawal with no excerpts. It compares the complete nested text bytes with the actual #17 scoped route, checks that a model-supplied cut/producer is rejected, and verifies writer-file hashes around every read. A separate same-profile file-open control demonstrates the child cannot write its source. `observed.json` contains only a reproducible synthetic receipt. No native OpenCode model callback is claimed by this check; the host integration is a separate boundary.
