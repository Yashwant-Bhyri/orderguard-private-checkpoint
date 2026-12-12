# Disposable synthetic private-ACK spend across consumer processes

Exact base `85514d9ef14f799e9a04965313caef3c15f3d4ab`. This is **only** an
offline fixture entrypoint, not a production/private-channel service, release
gate, or change to the accepted detached-pin CLI. It reuses the same audited
envelopes, actual standalone recipient, exact same-job output checks, existing
paired handoff and literal fake-container intake.

Explicitly create a **fresh** disposable SQLite ledger with
`state.provision(absolute_path, expected_sha256, offer_sha256)`. The trusted
test parent pins the canonical returned config bytes separately; the cfg binds
the exact offer/expected digests, private file's path/device/inode, and a random
nonce. The gate opens only the enrolled existing regular file `mode=rw` and
validates its immutable config row. Missing or different scope never creates a
replacement. The parent must not mint a different ledger/config for an existing
test slot. The code does not authenticate the external provisioner.

```sh
python3 -B -m research.offline_operator_fresh_process_spend --synthetic-test \
  --state-config state.json --state-config-sha256 "$TRUSTED_STATE_SHA256" \
  --expected expected.json --expected-sha256 "$TRUSTED_EXPECTED_SHA256" \
  --offer offer.json --offer-sha256 "$INDEPENDENT_OFFER_SHA256"
```

The existing one-use guard chooses the exact ACK metadata inside the synthetic
handoff. Its actual reader adapter **first** commits that same ACK in a
`BEGIN IMMEDIATE` transaction (SQLite DELETE journaling, synchronous FULL).
Only after a fresh matching readback may it call the named private slot reader.
The ledger retains the exact ACK, not either private member, a result, a public
display or a completion receipt. Once spent, no code resumes or refunds the
slot. Storage or commit ambiguity has no reader fallback.

The two fault points need a separate inherited fixture pipe supplied via
`--observer-fd`: `--pause after-spend` after confirmed commit but before the
actual private reader starts; `--pause before-reply` after the actual paired
readback and fake intake have computed projected bytes but before stdout. The
test parent observes finite markers, opens a **fresh SQLite read-only** connection
to witness the ACK, and sends actual SIGKILL to the first process. It then
runs a distinct CLI using `--replay-ack FILE --replay-ack-sha256 DIGEST` with
those same canonical ACK bytes. Fresh matching replay emits only the private
fixture marker `REPLAY_MATCHED_SPENT` and the fixed public neutral line/exit 2.
It opens no recipient, paired reader or intake and returns no cached output.
A different ACK also withholds, without claiming exact prior spend. Ordinary
relaunch on the spent enrollment likewise fails before a reader.

Verify only the new suite:

```sh
TMPDIR="$PWD" python3 -B -m unittest -v research.offline_operator_fresh_process_spend.test_process
```

This is same-intact-local-ledger consumer-process-loss evidence. SQLite commit
observation is not a power-loss or physical-flush proof. A rolled-back ledger,
authorized re-enrollment/replacement of custody, hostile storage, same-owner
tampering, multi-host liveness and exactly-once physical execution are out of
scope. `PRESENTATION_COMPUTED` means bytes returned by the test fake intake
only; it is not browser paint, application or user receipt. Availability after
an ambiguous spend is deliberately sacrificed rather than risk duplicate
handoff. No stock, OpenCode, actual browser, real custody, outbound network,
production data, PREP or RUN is used.
