# Export and reopen one acknowledged historical Memory receipt

An offline synthetic archival command, separate from the live writer, publication manager and MCP tool. It never overwrites a destination, moves a shard, resumes a writer, speaks for financial/account authority or publishes a restored view as current.

## Explicit local contract

- The host independently retains the exact SHA-256 of a UTF-8 acknowledgment JSON with `schema: "og.memory-archive.ack/v1"`, `scope: {tenant,book,generation}`, `producer`, `effective_tick`, `committed_seq`, `head_sha256` and `receipt_sha256`. The receipt must already exist in the selected synthetic shard's #17 archive; don't substitute a model's account or hash whatever was returned by a transplanted copy.
- Export takes the exact #21 layout pin and host-shard route. The owner, full scope, effective tick, currently published frontier, actual committed writer cut and stored prior receipt must agree with the acknowledgment. On a changed writer or publication lag it withholds; it doesn't export a stale live state just because a historical cut existed. It verifies the actual scope prefix and uses SQLite's backup API with the real source read transaction held. The live writer/layout are untouched.
- The SQLite archive image contains the **whole enrolled single-book synthetic snapshot at that cut**, including historical data or receipts beyond the one selected for reopening. It is not redacted, page-scrubbed or fit for private production data. The copied image has its live producer enrollment row removed and an archive-only acknowledgment marker added; the existing live reader and allowed layout bootstrap cannot use it as a current writer. The separate `archive.json` manifest is fixed metadata only, with no bodies, packet, key or source paths; preserve the exact manifest SHA and image SHA independently of a transfer. An operator with access to raw storage could bypass this prototype; local hash pins are not cryptographic source identity or a release permission.
- Opening matches the independently retained acknowledgment, exact manifest and exact SQLite file digest, verifies the archived scope/current non-enrollment and exact historical prefix, and reopens just the bound receipt. The opener verifies an exact private copy before creating the new selected destination. It writes `memory-archive.sqlite`, `archive.json` and exact `archived-receipt.json` (no re-render, added newline or in-packet mutation). Treat that packet as **historical only**, as specified by its companion manifest and command result. It cannot re-establish fresh output, an MCP handoff or publication authority.
- Source images are bounded to 64 MiB and the #17 capped prefix. The destination parent must already exist on a trusted local filesystem; both commands exclusively create a private new directory with read-only artifact files. The manifest is written last and sync occurs before success. A process loss during installation may leave a partial, unacknowledged destination; do not reuse it or infer success from a visible file. No re-layout, export of live keys, restoration of account authority, or cross-book copy is supported.

From repository root using the existing local MCP-enabled Python:

    python -B -m research.memory_archive_restore.cli export \
      --layout ROOT/layout.json --layout-sha256 PIN --shard BOOK \
      --ack ACK_JSON --ack-sha256 ACK_PIN --destination NEW_ARCHIVE_DIR

    python -B -m research.memory_archive_restore.cli open \
      --archive TRANSFERRED_ARCHIVE_DIR --ack ACK_JSON --ack-sha256 ACK_PIN \
      --manifest-sha256 RETAINED_MANIFEST_PIN --image-sha256 RETAINED_IMAGE_PIN \
      --destination NEW_RESTORE_DIR

Success statuses `EXPORTED` and `ARCHIVE_OPENED` emit metadata only and exit 0. Refusals emit no receipt/body; invalid/missing pin, wrong scope, changed live frontier, invalid transferred bytes or an existing destination exit 2. Do not regenerate the trusted expected hashes from the untrusted transferred copy.

A single offline functional gate invokes the actual CLI and on-disk copy:

    /usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' python -B -m research.memory_archive_restore.verify

It exports one exact acknowledged cut, advances the source, verifies stale export and wrong/missing bytes no-output, reopens the old receipt and image exactly into a new directory, and verifies both the actual read-only current and live-enrollment entry points refuse the archive as a writer. Original layout and unrelated live book remain exact. The scrubbed `observed.json` is synthetic metadata only.
