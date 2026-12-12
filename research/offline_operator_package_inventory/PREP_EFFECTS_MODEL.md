# Interrupted lag PREP: synthetic effects disposition

This additive diagnostic captures [P1's acknowledged effects distinction](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7640469782)
and [retained archive discriminator](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7640889162).
It consumes injected fixture claims, not logs, external observations, a database,
an operating host, or protected storage. It does not change the logical,
causal, inventory, pointer, or pair models.

- Missing acknowledgment does not imply rollback, no start, no effects, or
  permission to retry. The execution fact is reported separately from observed
  effects. Only an explicitly modeled independent no-start counterfact records
  not attempted. A pre-existing retained archive is compatible with no start
  for the present attempt; readback is not attribution.
- For the enrolled lag book and effective cut, require the exact retained C3
  publication and separate pointer pin, typed lag, and no current packet.
  Writer sequence 7 has only the first C4 event. Its pinned head follows the
  frozen logical encoding from C3/6 and the first C4 input, not a new stock
  capture. Both this step and the full writer sequence 8 can return lag.
  Neither proves archive retention. Missing/uncertain archive evidence at
  sequence 8 holds both lanes; independently observed absence at the bound
  index says only that the expected row was absent at readback.
- Separately scoped, independently shaped reopen of an existing exact C4
  archive verifies the expected inner digest and exact full canonical packet
  bytes. Equivalent bytes made by an ordinary route are reconstruction, not
  proof of an archived row. A C3 retained publication/earlier archive cannot
  stand in for C4. An exact C4 reopen changes only the modeled retention/effect
  assessment: no C4 publication/current receipt, attempt attribution, proven
  continuity, pair readiness, approval, or instructions to repair or run.

The labels and exact bytes are finite synthetic inputs; the model cannot
authenticate who reported them, establish ordering or custody, or certify
live behavior. Any real readback and any causal before/after attribution would
require separate nomination, authorized scope and independent witness proof.

Focused pure unit checks:
`python3 -B -m unittest -v research.offline_operator_package_inventory.test_prep_effects_model`.
