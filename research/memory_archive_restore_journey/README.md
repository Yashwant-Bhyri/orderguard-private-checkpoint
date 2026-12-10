# Memory archive restore journey

This gate follows one historical decision across export, transfer and restore. The live operator first serves east's original **25** and a separate west book's **90**. East's already published frontier and acknowledged decision receipt are exported. The live east writer then receives a correction, rebinds and publishes **15**. Opening a copy of the archive in a fresh directory recovers the exact original UTF-8 receipt bytes for **25**. The fresh process is unable to read the original live storage or export directory; a sandbox probe confirms both are inaccessible. Live east still serves **15**, and the west database, publication and MCP response bytes are unchanged.

The runner uses the supported operator and archive CLIs, true local source writes, and real stdio MCP sessions. Wrong-book acknowledgement, wrong manifest pin and missing archive image produce no receipt or selected restore destination; attempting a new export under a stale acknowledged frontier is also refused. A disposable copy of the restored SQLite image, with genuine old enrollment and publication files, cannot attach via operator preparation, return current evidence via MCP, acknowledge publication, or append through scoped source intake. These checks require contract-level refusals, not just missing files. The candidate database, enrollment and publication bytes remain unchanged.

Run from the assembled checkout with macOS `/usr/bin/sandbox-exec` and Python with the repository's MCP fixture dependency (tested with MCP 1.30.0):

```sh
out=$(mktemp)
python -B -m research.memory_archive_restore_journey.runner > "$out"
cmp research/memory_archive_restore_journey/observed.json "$out"
rm "$out"
```

All paths are disposable. Child processes have no network, an empty synthetic home, and write restrictions. The published result is a stable evidence receipt, not a copy of the archive image. The image contains one full scoped synthetic snapshot, not scrubbed data. This is historical recovery under independently retained exact pins, not a backup integrity signature, live disaster recovery, migration, support for restoring writer authority, or a throughput benchmark. It makes no promise against a host administrator editing the database; nothing enables an existing default or sends an order.
