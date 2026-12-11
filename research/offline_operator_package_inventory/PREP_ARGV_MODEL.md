# Synthetic acyclic PREP argv resolver

This narrows the producer vector in
[the static entry contract](PREP_STATIC_ENTRY_CONTRACT.md) following
[P1's source review](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7633245845).
It adds no executable entry and modifies none of the reviewed source pins.
The verifier vector stays out of this model.

1. `template_digest` pins exact fixed producer argv, including explicit
   interpreter and entry identities, with four positional, typed slots
   for the two evidence locators and their digest values. Slot records
   cannot be supplied as literal strings, reordered, repeated, or aliased.
2. `measurement_digest` consumes that template pin plus the independently
   enrolled admission, scope, issuer and selected frozen object-set pin.
3. `approval_digest` consumes template and measurement pins, the same
   admission/scope, a distinct approving issuer and independent effect
   scope. Neither upstream pin contains a final argv or its own digest.
4. `resolve_argv` checks exact independent anchors for those three pins
   and provenance. It substitutes late values from the enrolled record
   bindings, checks separately supplied observed object/custody/selection
   identities, then requires byte-exact ordered token equality to the
   supplied synthetic invocation. Names and matching hashes alone do not
   prove custody; equality here is over the modeled independent facts.

Each digest domain is an explicit versioned canonical ASCII JSON array
in declared order. The model's issuer and object pins stand in for prior
authentication and same-object measurement and are not produced by this
code. Lexical locator checks are not real path resolution, alias or
immutability proofs. No source/runtime inspection, file/clock read,
child invocation, acceptance of the full PREP packet, approval or
authorization occurs. The only success result is a synthetic argv tuple.

Run the new pure tests (Python 3.12):

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_prep_argv_model
```
