# Reopen an exact prepared briefing

The optional host companion archives the exact UTF-8 stdout of a successful [current evidence briefing](EVIDENCE_BRIEFING.md). It records what was **prepared locally**, not what was sent, delivered, read, or shown to a model. A reopened briefing is historical; it is never a fresh current read.

## Enroll a separate local archive

Choose an absolute path in a trusted local directory and set `ORDERGUARD_MEMORY_BRIEFING_ARCHIVE`. The archive must be a distinct, already enrolled append-only Memory database outside the directory tree containing the publication manifest and its current or old generations. Do not point it at a writer, manifest, or any export, even through a link. A writable archive must have one filesystem link and contain only its scope-bound enrollment header and valid prepared briefing records. The same configured `ORDERGUARD_MEMORY_EVIDENCE_SCOPE` binds capture and reopen. Capture also requires the existing writer, stream, and publication enrollment. Reopen needs only the archive and scope, not the current writer.

An operator can explicitly create a fresh scope-specific archive with the normal Memory writer before using the companion. This example requires a new path under the operator's control:

```sh
python - <<'PY'
from datetime import datetime, timezone
import os
from orderguard_memory.briefing_archive import configuration, HEADER_ID, HEADER_KIND, header_body
from orderguard_memory.store import Memory

path, scope = configuration(os.environ)
# Reserve a genuinely new file; do not bootstrap or overwrite an existing database.
with path.open("xb"):
    pass
mem = Memory(path)
try:
    mem.add(HEADER_ID, datetime.now(timezone.utc).isoformat(), HEADER_KIND, scope, "archive enrollment", header_body(scope))
finally:
    mem.db.close()
PY
```

In an uninstalled checkout, run these commands with `PYTHONPATH=python`.

## Capture and reopen

```sh
python -m orderguard_memory.briefing_archive capture --claim stored_count --valid-at 12
python -m orderguard_memory.briefing_archive reopen --report-id 'briefing/<digest>'
```

Capture launches the actual terminal module once. It records exactly what that process returned in UTF-8, checking displayed proof references and hashes from the same output. It prints a JSON receipt with a deterministic scoped report ID, sampled writer frontier, byte count, digest, and `PREPARED_ONLY` status. The ID binds scope, stream, claim, effective tick, and sampled writer sequence and head. The separate content hash commits the exact display. A byte-identical capture at the same ID is idempotent; different data at the same ID fails instead of replacing it. Capture will not file an unpublished or unresolved briefing. It checks the archive, writer, manifest, and active export's actual file identities before and after the CLI read and again around the append. An observed replacement, changed publication, alias, or mixed-purpose archive is refused without a committed archive write. Comparing file identities and stamps is a defensive check for accidental changes, not atomic coordination with an untrusted host or a claim of unchanged writer progress.

Reopen uses a read-only transaction over the pre-enrolled archive, checks its scope and append-only chain, and rechecks the prepared record, quoted spans, ID, and whole display hash. A success writes just the original terminal bytes to stdout, including the final newline. It does not query or render the current source again. Missing or corrupt records and scope bindings produce no briefing bytes; an absent archive is never created by either command. Exit codes: 0 success, 2 invalid invocation, 3 unavailable or invalid, and 4 unknown report ID.

This is a small experimental archive (up to 32 MiB, with each briefing capped at 256 KiB) for operator-controlled files. Output parsing intentionally fails closed if the terminal display contract changes. Proof references are the ones displayed in the briefing; the archive does not rebuild dependency graphs or reverify an old source against today's publication. Its chain is not a signature, external attestation or defense against a malicious host rewriting the database. It supplies no delivery guarantee, authorization, currentness, automatic retention, or power-loss certification.
