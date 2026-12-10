# Read a host-enrolled joined evidence packet

Offline research consumer. The host supplies the previously enrolled **complete** request and an independently trusted packet SHA-256. Never copy the producer's offered digest into a fresh enrollment merely because the bytes look plausible. Source metadata and hashes alone are not authorization or authenticated provenance.

```
python3 -B system_one_read.py --enrollment operator.json < canonical-packet.json
```

Keep operator.json outside the input stream. Its fields are:

- `request`: exactly `scope`, `claim_key`, `valid_at`, `known_cut`, `required_keys` from the host's enrolled question. The sorted declared keys include the root; evidence for a narrower question is never fallback.
- `packet_sha256`: independently pinned SHA-256 of the entire canonical v1 UTF-8 packet, no newline. No pin means no display. Verify or transfer the pin out of band; this CLI does not discover it. A pin is not a freshness certificate.
- Optional `source_text`: a map from opaque source IDs to exact independently supplied source text. Only in this mode does the receiver verify that each quoted UTF-8 byte range belongs at those offsets in the complete source. Without source text the receipt says the source ranges were **not** independently checked; quote length/digest and whole-packet pin are still mandatory. This small 1 MiB packet/4 MiB enrollment tool is for a bounded paper case, not general versioned source storage.

It reads a single complete canonical JSON object to EOF before emitting a view. Exact known cut is not wall-clock freshness. Success exits 0: an evidence-only resolved display or an explicit unavailable/contradicted status without excerpts. Wrong scope, effective tick, cut, closure, revision shape, range, digest, ambiguous encoding, missing enrollment, or trailing bytes exit 2 and no stdout. This tool does not fetch off-box sources, modify a ledger, adjudicate intent, authorize actions, claim receipt at a model or change a default.

Run the synthetic endpoint controls from this directory with `python3 -B -m unittest -v test_system_one_read`. These test a valid two-source multilingual positive, genuine narrower request at matching cut, a relabeled missing leaf even after rehashing, shifted bytes in a complete source, no evidence on unresolved status, and a real stdin pipe that completes a canonical prefix but supplies trailing data before EOF. Synthetic tests alone are not a native Memory→System One integration pass.
