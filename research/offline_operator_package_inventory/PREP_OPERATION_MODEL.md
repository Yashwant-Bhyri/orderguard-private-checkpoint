# Ordered synthetic PREP operation receipts

This is a pure, inert model against
[the physical nomination draft](PHYSICAL_PREP_NOMINATION_DRAFT.md).
It checks an already supplied independent synthetic oracle and observations;
it does not start, wait for, retry or cancel anything. No measured clock is
read. Ordered timestamps, request/config, output, writer and pointer
digests are synthetic assertions, not proof of host observation, identity
or custody. Use no source of authority from this module.

Healthy and lag have four child rows each: layout prepare, initialize C1,
publish C2 with exact previous pointer, publish C3 with exact previous
pointer. C1 has already been locally written at layout prepare. Both the
prior exit and EOF must be observed before accepting the next operation's
reported start. Last complete phase is the confirmed count. Extra rows,
gaps, wrong scope or expected bytes, and ambiguous effects stop with no
pair. A settled nonzero exit with scoped pre/post observations is recorded
as partial failure, not a claim that every effect was observed or rolled
back. Later rows remain unvalidated (not asserted unattempted).

The only returned pair on success identifies completed terminal **stock
operation rows**. It is not a v3 plan, authenticated seal, outbox,
authority, acceptance of the full writer prefix, an in-process C2/C3
stock readback, C4 ancestry/lag proof, actual phase/custody evidence, or
permission for PREP or RUN.

Run only the new local pure synthetic tests (Python 3.12):

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_prep_operation_model
```
