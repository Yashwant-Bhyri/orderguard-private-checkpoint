# Path 2: Memory maintainer acceptance handoff

**Status:** local acceptance verified; native joined acceptance not run. Path 2 lead owns local evidence, an authorized Memory maintainer owns the native contract decision, and a non-author must reproduce the native controls. Keep evidence-only as default. This handoff does not request or authorize activation.

## Reproduce the actual local path

From the repository root on the PR branch (or use the frozen local implementation at `d833005f`):

```bash
set -euo pipefail
D=research/system_one/path2_slice/long_coverage
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT

offer() {
  python "$D/review_handoff.py" --route "$1" --budget-bytes "$2"
}
receive() {
  python "$D/receive_evidence.py" --expect-route "$1" \
    --expect-scope mina-incident-review \
    --expect-known-cut 2026-11-23T12:00:00Z --budget-bytes "$2"
}
offer broad 4127 > "$T/broad"
offer reported-scorecard-scope 4127 > "$T/narrow"
receive broad 4127 < "$T/broad" > "$T/broad-receipt"
receive reported-scorecard-scope 4127 < "$T/narrow" > "$T/narrow-receipt"
if receive broad 4127 < "$T/narrow" > "$T/rejected"; then
  echo "unexpected narrow-as-broad acceptance" >&2
  exit 1
else
  test "$?" -eq 2
fi
test ! -s "$T/rejected"
```

| Matching request | Canonical packet | SHA-256 |
| --- | ---: | --- |
| Broad owner review, P01–P07 | 4,127 bytes | `162d76e5270883f3d96def6e0143188b8c71c0e7058b6d406a53e444595a35be` |
| Coordinator's reported scorecard scope, P04 + P06 | 1,361 bytes | `d9e54654e932f651fbd2d12dd174bd70921888e5b66cc2c355ff04980dbacf9b` |

Matching routes return unchanged canonical packets. The narrow receipt explicitly leaves the broad question unevaluated. The denial uses the same scope, cut and sufficient byte cap, so rejection is about the question, not size. Relabel-and-rehash and required-P07 omission controls in `test_path2_verified_evidence_intake.py` likewise emit no packet or digest. This proves only a pinned, public fictional offline round trip; it does not authenticate source/producer identity, prove prior presentation or delivery, or establish native receipt or state.

## Sign-off needed before native re-entry

An authorized Memory maintainer should confirm in this PR, or link an approved versioned record, for one explicitly read-only synthetic/disposable route:

1. **Identity and question:** identify the approved environment and reader interface/version; bind the receiver's independent typed request to the exact tenant, book, mandate, scope, review ID, generation and question/route. Specify which authoritative record supplies these fields; never accept them solely from the offered packet.
2. **Cut and coverage:** specify knowledge and effective cut semantics separately (precision, boundaries and what was knowable vs effective). Pin the required source IDs/versions and span coordinates/digests, declared coverage and prerequisites, canonical encoding and exact cap, and separately state whether any enclosing message has its own cap. An unverifiable required source is unavailable, not unchanged or a partial answer.
3. **Matched run and independent controls:** capture a real matched allow for that authorized fixture and a same-cap narrow-as-broad deny. Run separate wrong-review, wrong-generation and unavailable-required-source controls, varying only the tested input against a healthy matched capture. Wrong identity must be denied before calling Memory; no denied payload, digest or fallback. Preserve an unrelated sibling and record before/after state plus observed outbound requests: no writes, effects, authority changes or new trading; declared read traffic only. Record commands, interface/version and fixture-safe expected vs observed results in PR #3. Require non-author reproduction before claiming joined acceptance.

Without that approval and matched evidence, keep native join queued behind the gate. Another workspace's run is not evidence for this review. The held-out and human pilots are separate: obtain a separately controlled custodian, verified builder read denial and eligible readers before preparing or opening sealed materials.
