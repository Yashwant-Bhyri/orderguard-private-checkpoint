# Offline System One pickup receiver

A single evidence-only research entry point after the [legacy compatibility result](../pickup_receiver_compat/README.md). Base `408fcb2c6c2fb2162563419f825fc95d732b21f9`, reservation [issue #1](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7612385717). It accepts one complete framed P3 pickup result, not its extracted receipt, a redacted capture alias, or the old joined-evidence envelope. P3's picker and all existing receiver tools are unchanged. This does not call pickup, open job or inbox storage, emit a decision, or establish a native handoff.

```sh
python -B -m research.system_one_pickup_receive.receive \
    --enrollment HOST_ENROLLMENT.json --enrollment-sha256 HOST_ENROLLMENT_SHA < PICKUP_FRAME
```

The separate fixture host supplies the path and its independently expected canonical enrollment SHA. Stdin accepts exactly one canonical UTF-8 JSON object (keys sorted, compact separators) with no LF or with exactly one trailing LF as emitted by the stock pickup CLI. The matching `wire_sha256` is pinned on the **exact complete frame including LF if present**, prior to receiving it. Do not accept a caller's digest as the expected pin or rehash a candidate to enroll it. Enrollment itself must be canonical JSON without LF. The bounded receiver uses read-only file access.

## Independently fixed enrollment

The exact field set is `schema` (`og.system-one-pickup-receive.enrollment/v1`), `scope` (`tenant`, `book`, `generation`), `review`, `dependency`, `producer`, `job_id`, `notice_id`, `historical_cut`, `current_cut`, `historical_receipt_sha256`, `current_receipt_sha256`, `wire_sha256`, and `source_text`. A cut is the stock object with scope, committed sequence, head SHA and effective tick. The notice ID is the exact 64-hex identifier, never a substituted alias. For verified output, `source_text` maps the four exact occurrence IDs to complete trusted originals. For unavailable output it can be empty. The fixture uses distinct cuts at the same effective tick and a two-span required closure: one source dependency and one enrolled decision, no optional lane. See [fixture.py](fixture.py) for hand-authored fictional inputs and [verify.py](verify.py) for the separately frozen author pins.

- **Verified**: strict status/shape/authority and enrolled job/notice, exact old plus current cut and recomputed receipt digests, exact full-original SHA and UTF-8 byte-range SHA/quote per span. The historical receipt is explicitly typed historical. The changed source is precisely the admitted current dependency span, with an occurrence after the old frontier and a different original digest. Equal visible wording does not invalidate an otherwise exactly enrolled fresh occurrence; equal wording cannot substitute a different cut.
- **Unavailable**: exact own enrolled pending job and notice, plus typed unavailable. It returns neither historical fallback nor a current cut, value, excerpt or packet. The scope/review labels come from the host enrollment and do not attest current source evidence.
- **Refused**: exit 2, fixed `{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}`; no identifiers, existence hints, packet, excerpts or diagnostics. Verified/unavailable exit 0. Output is canonical UTF-8 JSON without LF; successful views are evidence-only and do not authorize action.

This checks exact pins supplied by a controlled synthetic host, not independently discovering writer-chain truth, receipt custody, authorization, current admission, cross-store atomicity, or delivery. A real join still needs independent receiving-side approval, a trusted host-current record and approved read-only scope. No defaults, code outside this directory, providers or Memory approvals change.

## Author evidence

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
    python -B -m research.system_one_pickup_receive.verify
```

Compare stdout byte-for-byte with [observed.json](observed.json). This invokes the real receiving CLI against newly written fictional fixtures, not against a rerun of pickup or the legacy decoder matrix. It checks both frozen single-LF outcomes, a separately pinned no-LF equal-visible-words positive, and fixed refusal for identity, proof, authority, source-byte, wire-pin and framing faults. An outside file inventory confirms identical bytes, inode, mode and mtime through each call. No actual host or live data.
