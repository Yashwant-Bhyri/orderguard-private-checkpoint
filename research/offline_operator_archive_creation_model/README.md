# Synthetic C4 archive creation attribution

An exact readback establishes retention at that read, not who created the
archive. This private, in-memory comparison requires explicit absence from a
complete scoped lookup, a durable index insertion for the enrolled attempt,
and a complete readback of the indexed row bound to that same insertion
event and exact packet digest. All three are ordered in one enrolled journal
lineage, not by independent wall clocks. The index identity binds the
enrolled inner digest separately from the full canonical packet digest.

`ATTRIBUTED_MODEL` means exactly that the injected inputs form this shape.
Anything missing, contradictory, preexisting, substituted, acknowledged
without insertion, or deduplicated is `UNVERIFIED`, not proof of
noncreation. Digest agreement or a fresh reconstruction cannot replace a
read of the indexed row. Labels do not authenticate roles, prove custody or
verify that the insertion event, index read and lookup actually occurred:
an authorized independent observer and trusted journal must supply and
authenticate those role claims and the row’s origin event. Nothing here rules
out intervening deletion/reinsertion or proves continuous custody. An
existing protected readback alone remains retention-only. The model performs no reads, writes or publishing; it proves
no release readiness, authority, delivery, currentness, or continuous
retention. No stock launcher, PREP/RUN, or public status wiring is included.

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v research.offline_operator_archive_creation_model.test_creation
```
