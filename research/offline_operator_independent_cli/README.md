# Detached expected pin for the independent synthetic CLI

Exact base: `4b26ab39dc58fa261bb18eabf09b7c3df61afc2c`.
The fixed-vector entrypoint is unchanged. This **test-only** successor lets an
independent fixture custodian supply two new disposable files. The trusted
test parent must furnish the expected manifest SHA-256 separately from the
offer and approval cannot come from either file. This API verifies the bytes
against the pins; it does not authenticate whoever supplied the pins. A demo
caller allowed to replace the entire trusted manifest/pin is outside this check.

```sh
python3 -B -m research.offline_operator_independent_cli --synthetic-test \
  --expected expected.json --expected-sha256 "$TRUSTED_EXPECTED_SHA256" \
  --offer fictitious-offer.json --offer-sha256 "$INDEPENDENT_OFFER_SHA256" \
  --ack-mode readback
```

Both files must be distinct regular single-link files, canonical sorted
compact UTF-8 JSON, bounded to 32 KiB, with no terminal LF. Neither contains
its own trusted digest. The synthetic enrollment tenant starts `inert-` or
`synthetic-`. Take the full detached digests from the test fixture custodian,
not from stdout or from a suggested digest in offered content.

- Expected manifest: `schema: "og.synthetic-independent-target/v1"`;
  `target: { enrollment, stdout_sha256, trace_sha256 }`;
  `inventory_sha256`; `seal: { observations: { length, sha256 },
  teardown: { length, sha256 } }`; `rendered_sha256`.
- Offer: `schema: "og.synthetic-independent-offer/v1"`;
  `offer: { enrollment, view, stdout_sha256, trace_sha256 }`.
  The two enrollment objects use the existing standalone-recipient
  enrollment schema. Test expectation describes the target; a wrong-arm
  offer may instead have an independently enrolled, valid donor.
- Private records use the existing same-job synthetic receipt format and
  names: fixture roles `lineage/pickup/system_one/callback/recipient`,
  sender `fixture-producer`, reviewer `fixture-reader`. The plan digest
  for the synthetic private `Binding` is the canonical target enrollment
  digest. The non-recipient frames remain invented placeholders and the
  teardown companion is only a fixture record, not cleanup evidence.

One unchanged recipient is started for a validly pinned offer. The trace and
actual accepted ingress bind exact run and input; the observed stdout must
bind the target job, review, scope, notice and **full** cut before any private
attempt. After exact private readback, the existing Node intake renders the
allowlisted projection into a fake container. Public output is only those
literal rows (status 0) or a fixed neutral line (status 2; empty stderr), not
IDs, holder notes, whole receipts, private statuses, challenges, or digests.

`ack-only` supplies the exact fixture ACK with no committed pair: the real
readback attempt fails, and intake is never started. `replay-same-ack`
deliberately sends the same exact ACK once after successful readback on the
**same in-memory object**: the second ACK is refused before reading and there
is only one display. Neither mode retries the operation. No running process
or durable external replay registry is implemented; fresh CLI invocations
can each independently report a result. A real release would still require
independent custody, authenticated transport, and an authorized durable
execution boundary.

New suite only:

```sh
python3 -B -m unittest -v research.offline_operator_independent_cli.test_entry
```

The author test oracle uses separate invented inputs; a non-author can build
different ones. Valid wrong run/review/tick donors each reach one accepted
standalone recipient but get no private or public work. Detached pin
mismatches refuse before a recipient call. No old suite, stock/OpenCode,
actual browser, network, authorized host acceptance, PREP/RUN, or
production action is involved.
