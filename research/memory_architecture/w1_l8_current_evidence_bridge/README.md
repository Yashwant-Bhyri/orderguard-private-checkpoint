# Verified local originals through the current Memory reader

The local-paper operator can ask for the exact verified original that Memory has committed and published. The bridge does not claim that the native receiver is current, that nothing was missed upstream, or that any paper effect is a real execution or settlement. It does not approve, submit, settle, retry or mutate an order.

| Step | Observed result and boundary |
| --- | --- |
| Read the earlier held snapshot | Ingress verifier: no completed original; no writer import. |
| Admit native event 3, 60 fictional units | Memory writer commits arrival 2. The current tool returns the typed projection and exact canonical signed native body at 2. The other original is missing. |
| Admit distinct native event 1, 40 fictional units, without publishing yet | Memory writer commits arrival 3. Both current reads return `PUBLICATION_LAG` without proof. A separately pinned historical cut 2 still returns the original 60-unit proof. |
| Replay and atomically publish the verified Memory journal from a fresh publisher process | Current reads at Memory arrival 3 return both originals independently. The complete 60-unit proof array is unchanged; the fresh 40-unit result carries its own original identity and native body. |
| Duplicate or conflicting delivery | Writer-seam controls: the exact same original is a native `Memory.add` no-op; a changed receipt under the same occurrence ID is rejected. An invalid native pin does not commit. No correction or other unsupported effect gets a proof. |

## Boundaries

- A trusted host process invokes the [pinned native verifier and signed-body adapter](../w1_l8_signed_projection/README.md). It does not accept a tool/model DTO as an import. The native original identity is in its independently verified canonical body. The writer keeps one immutable entry per occurrence containing the exact canonical signed UTF-8 body and its typed receipt, with the original scoped claim key and provenance. The source of arrival time is the committed native **Memory** sequence, not a synthetic time passed in by the legacy comparison fixture.
- The local writer is one scoped append-only `Memory` store with its bound first row. The separately run publisher verifies and replays the committed prefix, derives the existing evidence export, and activates an immutable generation through an atomic manifest. The normal `read_current_memory_evidence` server independently samples that live local writer and accepts only a matching projector generation. Issuer/native-head coordinates remain provenance; they are not the Memory writer clock.
- A distinct arrival advances the **shared local scope frontier**, so both current queries pause during lag even though the first original is unchanged. This avoids accidentally serving a stale overall publication; it does not measure selective publication or cross-scope concurrency. The static archived proof is semantically historical. The tool's fixed `valid_at: 1` just selects the enrolled fictional occurrence and is not a business timestamp.
- This bounded bridge has one trusted importer and no authenticated service, multi-writer deduplication, distributed durable native delivery, live receiver, correction intake, compaction, or production release. A same-ID different receipt is a synthetic conflict control at the trusted writer seam, not a newly verified native signature or a general amendment policy.

## Reproduce

Use the project's local Python/MCP dependencies. From the repository root:

```sh
d=research/memory_architecture/w1_l8_current_evidence_bridge
PYTHONPATH=python python -B "$d/bridge.py" observe > /tmp/orderguard-l8-current.json
```

The runner creates one temporary writer/manifest directory, invokes actual stdio, and uses only the checked-in synthetic fixture and pinned public verifier material. `--adapter` can point at an explicitly trusted copy of the sibling script during independent development. It has no model/provider or receiver settings, and leaves the native database/pins unchanged. [Observed successful run](observed.json) was on product commit `e489c35e9633124dd3c7982476c6b077c9082af8`; compare results ignoring the reported checkout revision if repeating at a later documentation commit.

Independent contract check on a fresh report (the reviewer also reran the actual bridge, not just the saved artifact):

```sh
PYTHONPATH=python python -B "$d/bridge.py" observe \
  | python -B "$d/check_independent.py" "$(git rev-parse HEAD)"
```
