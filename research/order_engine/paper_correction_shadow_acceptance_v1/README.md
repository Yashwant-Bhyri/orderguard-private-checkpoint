# What the source changed, and what it didn't

The frozen native paper order still says **16 SYN**. At the earlier independently pinned local inbox cut no proposal was visible; four simulated seconds after that original event, a separately enrolled source's signed proposal was visible: **use 15 units instead**. The claim refers to the original moment, but was signed as reported three seconds later. Backdating its claimed effect cannot change what was known earlier. This is one adjacent revision-1 → proposed revision-2 comparison; it is not a new fill or account balance.

## How this was independently checked

* Anchored an **external** SHA-256 of the public custody bundle (`5aecb5ee…c1ffd`) and the [preregistered contract](../paper_correction_source_admission_spec_v1/CONTRACT.md). In a separate Python implementation, validated the local Ed25519 original, the distinct custodian-signed correction role, the signer/key type and its fingerprint, the exact native scope/query/occurrence/predecessor receipt digest and the independently drawn cut. Domain separation prevents a signed original, role, proposal and cut from standing in for one another.
* Verified the custodian's ordered finite list of envelope digests + observed times at every published cut; checked the exact envelope's signature and scope, epoch, native head, unit, versions, known/effective times and predecessor digest. Then launched the genuine read-only native CLI with the external enrollment pins in fresh processes (not its capture/issuer). All ten named cuts agreed with this independent reading. The resulting two signed conflict branches both *dispute*: a material change under the same command ID or two competing successors to the same original. The exact repeat stays one unique proposal.
* Four extra public-reader requests changed **only external trust selectors**, not the sealed inputs: using the old signed empty cut for the later pinned-head question, later cut for the earlier question, the real source fingerprint as if it were custodian, or a real proposal digest as if it were the correction grant. None returned a replacement. Wrong source signature, scope, epoch, predecessor and actual older native head were separately exercised in the authority campaign.
* These are 10 **alternate input cuts**, not 10 orders or independent venues. At any moment the anti-staleness claim is relative to the operator-provided pin. The valid earlier cut with its **own** pin still gives the correct historical view. Signed cut snapshots are not a global latest-head service; the code checks each finite prefix's committed envelope list, not a distributed consensus chain.

**Unchanged economics.** The [physical ledger observer](../paper_correction_shadow_observation_v1/witness.json), SHA-256 `5961d29c62fb9ddc05ac847e25a0b9a7f25666fd2dd5402fb05af0035c1d74e5`, separately checked the whole physical SQLite file and both originals: 16 SYN/$160 and the unrelated 3 SYN/$30, all unchanged. We do not count that as another economic run here. Both original and candidate role belong to this new generation, not to the previous 40/60-unit study. Nothing supplies a new signed price or money result. If someone asks how many are working, cancelled, freed up, booked differently or settled, the signed proposal does not answer.

**Narrower than the full design oracle:** no revision 2→3, no missing-*field* signed input (there was a wrong predecessor digest), no zero-unit/bust or price correction, no propagation through rotation, revoked roles, crash/restart durability or two independent issuers. The actual reader's declared numeric predicate allows zero units; our prior bounded oracle excluded them. No signed zero case was presented, so this lane does not accept zero as a tested bust or endorse promotion. The role's epoch in this packet is externally pinned; this is not proof of live entitlement or off-host custody.

## Reproduce

From the Mac checkout, with already-installed dependencies:

```sh
d=research/order_engine/paper_correction_shadow_acceptance_v1
sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
  .venv/bin/python -B "$d/read.py" | cmp - "$d/witness.json"
```

The verifier only opens known public fixtures, consumes a frozen signature, prints a receipt, and runs the existing native read path. No key generation, private keys, new issuer, SQLite writer, economic simulation or external call. The [independent result](witness.json) has SHA-256 `d984f187f62c4b0e3f0809ae9654807a78915c91d30a890e3803022e60e9b6b9`.
