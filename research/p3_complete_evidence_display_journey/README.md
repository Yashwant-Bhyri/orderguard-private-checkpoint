# Independent bindery replay: both required spans or neither

Reviewer [independent oracle](PREREGISTRATION.md) and [redacted actual observer and inventory receipts](observed.json). Exact author CLI `0335b5972a520db6b4c3c2c86428444679b99dd5`, parent `397fccc51a14bfcdd1a5d3b93488bd8b9bae7a90`. Five author files were independently matched to the pinned Git blob IDs and neither author fixture nor replay was invoked.

| Independent case | Observed |
|---|---|
| Complete C2, earlier C1 manually selected | C1 remains separately historical/pending. The stock fresh read supplies exactly two required occurrences: root “set tray layout B” at UTF-8 [9,26), and supporting source “left shim 4 mm” at [8,22). Each occurrence, full source digest, span digest and common sampled scope/cut match the independent oracle. |
| Required leaf withdrawn, newest cut aligned | A separate read-only stock witness sees the active root, exact bytes and dependency on that specifically withdrawn occurrence. The lookalike is genuinely retrievable as optional through a different observation at the **same** cut. The enrolled proof returns `REQUIRED_UNAVAILABLE / WITHDRAWN_REQUIRED_CLAIM`; actual view has no root-only or substitute span. |
| Genuine C3 commit while publication remains at C2 | Separate stock read confirms publication lag. New display is current-unavailable, C1 still pending and no earlier/current span reused. |
| Foreign notice; wrong book/review/generation; host pin names wrong leaf | Foreign ID yields no foreign notice while retaining separately verified own-scope current proof. Wrong scope/review/generation make zero inventory or current reads. Wrong leaf returns no current spans, despite valid underlying C2 stock proof. |

Nine independent display invocations: eight observed originals under profile/audit, and one direct CLI match. Five audited stock current reads, five audited local inbox lookups and ten read-only SQLite opens. Nine separate stock inventory subprocesses preserve the exact older pending and newer locally acknowledged events. Each underlying display matched byte/inode/mode/mtime snapshots before and after. Audit gates prevent write opens, mutation APIs and network/transport calls; the macOS profile also denies network and file writes. Intentional setup mutations and the C3 transition are outside observation. Captured events and current proof receipts receive stable aliases only **after** independent exact matching. Scope and replay are wholly fictional, not an authorization surface.

**Not exercised:** a root-only packet with an independently recomputed digest inserted into *this display*. The actual CLI has no permissible packet input seam; the runner does not stub the stock reader to manufacture that observation. This reviewer shows missing/withdrawn required evidence on the actual stock read and wrong declared leaf on an otherwise valid C2 packet. It does not claim replay of the separate downstream packet-adversary benchmark.

## Reproduce

Apply the reviewer directory to the exact base plus the exact author research directory. From the assembled macOS checkout using the existing fixture Python/MCP environment:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.p3_complete_evidence_display_journey.runner > "$out"
cmp "$out" research/p3_complete_evidence_display_journey/observed.json
```

This is a two-span, one synthetic enrollment, sequential-read display result. No atomicity, external delivery, native adoption, publication/catalog identity, production support, model receipt, evidence reuse or action authority. No stock, default, external service or queue change.
