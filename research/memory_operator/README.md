# Operator commands for a prepared synthetic Memory workspace

This one local development CLI operates #20's independently enrolled per-generation SQLite shards. It is not a deployment, account login, import/restore tool, or broker/receiver. It opens no network connection and doesn't change stock defaults.

Before preparing, put the **already initialized and correctly scoped** #17 `writer.sqlite` and independently hash-pinned #18 `enrollment.json` in each child directory of a private root. The operator supplies a fixed route ID, directory name and enrollment pin per book. The command may create missing stable publisher locks and must not be told to use an untrusted path. It never creates/fills a SQLite database, rewrites an existing layout or enrolls new authority.

From the checkout, using Python with MCP enabled, append one `--book` per additional host route:

    python -B -m research.memory_operator.cli prepare --layout ROOT/layout.json \
      --book 'nursery:nursery:PINNED_ENROLLMENT_SHA256'
    python -B -m research.memory_operator.cli verify --layout ROOT/layout.json --layout-sha256 LAYOUT_PIN
    python -B -m research.memory_operator.cli health --layout ROOT/layout.json --layout-sha256 LAYOUT_PIN --shard nursery
    python -B -m research.memory_operator.cli mcp --layout ROOT/layout.json --layout-sha256 LAYOUT_PIN --shard nursery

Retain the exact `layout_sha256` from preparation outside the model, rather than silently recomputing a replacement. `verify` checks manifest bytes, physical routing and stored scope membership; it does not verify evidence or publication freshness. Preparation validates existing files/scopes before creating missing locks, then atomically installs a new manifest without clobbering an existing path, syncs it and acknowledges the digest. An OS error or interruption can leave newly created stable locks or an unacknowledged pending manifest link. Nothing repairs or overwrites either automatically; inspect the local filesystem and use a verified, explicit operator recovery. Never remove or replace a stable publisher lock while a worker is in use.

`health` reads only scoped frontier and publication metadata. It emits the committed and published sequences and a classification of `PUBLICATION_ALIGNED`, `PUBLICATION_LAG`, `PUBLICATION_UNAVAILABLE`, `PUBLICATION_MISMATCH` or `SHARD_UNAVAILABLE`. Alignment **does not mean** a current dependency, byte-budget, claim or quote is usable. An aligned withdrawn or stale prerequisite still returns unavailable in the actual evidence tool. Health does not read source bodies, create a receipt, move the pointer or confer authority. Exit 0 means aligned metadata; exit 3 covers observations that aren't ready, and exit 2 covers invalid layout before observation. A bad/moved/unrecognized layout is not replaced with an inferred one.

The `mcp` subcommand launches the existing #20 read-only SDK stdio tool for one host-enrolled shard, without writing any banner on stdout. The model still has no arguments for route or cutoff. A failed manifest or route refuses before startup without surfacing source data. In an isolated fixture deny network and writes to evidence/config paths in the MCP process. Publishing is **separate and explicit**:

    python -B -m research.memory_operator.cli publish --layout ROOT/layout.json --layout-sha256 LAYOUT_PIN \
      --shard nursery --sequence ENROLLED_SEQ --head-sha256 ENROLLED_HEAD --initialize

For later publications use `--previous-sha256 PREVIOUS_EXACT_PUBLICATION_SHA256` instead of `--initialize`; #19 supplies writer-snapshot verification, CAS and stable-lock semantics. Neither health, verify, prepare, nor MCP calls it implicitly. Status and path identity pins are local to storage; export/restore, moving files, changing generation and deployment stay outside this surface.

Run the narrow offline operator lifecycle from repository root:

    /usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' python -B -m research.memory_operator.verify

The gate exercises actual CLI subprocesses and verifies existing writer bytes remain unchanged by preparation, refusal on repeat/wrong pin, explicit publish, metadata-only no-publication/aligned/lag, and error-only MCP refusal for an unknown shard. The actual launched tool's positive evidence and native trajectory use a separate integration workflow. `observed.json` is a synthetic metadata receipt.
