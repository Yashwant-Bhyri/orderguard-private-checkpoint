# Synthetic two-case PREP pair-read diagnostic

Distinct from the causal event model, the per-case v3 RUN consumer, and
the post-RUN observation/teardown pair. Based on the [two-case consumer
review](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7634114617)
and [protected reopen review](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7634440974).

The independent oracle fixes the pair, PREP attempt, observation window,
separate producer, cleanup observer, fresh opener and order witness,
custody identity, and exact healthy and lag case/scope/run/root and role
member pins. The modeled cleanup concerns PREP temp, never retained roots
or future RUN scratch. Two fresh opens must match both retained cases and
occur after that cleanup according to the separately supplied event
ordering witness. Equal ticks alone cannot establish order; the window
closes explicitly and no observation may lie after the modeled check
time. Byte digest, exact length, ordered role and object identity are
required for every member. No digest-only label, ACK, pre-cleanup handle,
third stock/foreign lane or expected wire output replaces retained bytes.

The bytes are opaque to this checker: pinned plan/census, three role
inputs, frontier, pointer, phase observations/order facts/oracle. Byte
binding is not canonical parsing, interpretation, observed RUN output,
proof of physical cleanup, or authenticated storage/role evidence.
Independent pin and identity provenance are modeled inputs only.

Even when both reopen matches pass, a distinct exact expected and
supplied, current per-case RUN decision must match the selected plan and
choice, authority generation, pair/attempt/window and validity interval.
A successful diagnostic only says **next existing gate**; it returns no
plans, seals, argv, release state or authority. No cleanup, filesystem,
process, network, stock system or execution has been added.

New local pure tests (Python 3.12):

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_prep_pair_model
```
