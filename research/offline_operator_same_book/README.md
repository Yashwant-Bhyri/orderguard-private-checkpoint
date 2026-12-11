# Same-book offline operator rehearsal (synthetic)

From the checkpoint repository root, using existing Node and stdlib Python:

```sh
node research/offline_operator_same_book/rehearse.mjs
node --test research/offline_operator_same_book/rehearse.test.mjs
```

The separate command does not invoke the older rehearsal, alter its capsule,
or exercise any stock process. Its base is
`b950aa47de49bbd61808df68601c64ddf29c57f7`. It imports the unchanged modeled pane,
typed status, exact public projection and cohort barrier through their normal
source paths. No dependencies are installed.

The enrollment is one fictional tenant/book/generation/shard/review/request,
tick 611 and writer sequence 8 **and exact head**, with held publication 6
and exact current publication 8. Each requested observation comes from a
real bounded Python child's stdout over one versioned length-prefixed frame.
The receiver requires the expected phase, EOF, zero exit and no stderr.
Accepted fixture payloads match the exact enrolled scope, pointer and raw
payload hashes; the accepted quote spans are checked by the unchanged card
projection. The two negative rechecks travel through the same fresh
`current` transport envelope, but encode either the older publication for
the right book or the right numeric cut for a sibling book.

| Separate trajectory | Fixture children with zero exit / accepted transport frames | Pending / evidence pane commits | Terminal observation |
| --- | ---: | ---: | --- |
| Pointer only, no recheck | 1 / 1 | 1 / 0 | Same fixed pending paragraph |
| Explicit current recheck | 2 / 2 | 1 / 1 | Empty at generation handoff, then exact four evidence rows |
| Fresh wrapper, stale same-book projection | 2 / 2 | 1 / 0 | Empty after handoff; wrong publication; no further read |
| Fresh wrapper, sibling at same cut | 2 / 2 | 1 / 0 | Empty after handoff; wrong scope; no further read |

All four have zero additional read attempts, returned frames, children or
commits at the modeled selector-only transition. New reads occur only on the
explicit synthetic recheck, once; each trajectory has its own pane.
Old status handles cannot repaint the new generation, post-publish replay
cannot add another commit, and modeled same-attempt closure is required before
each publish. A copied row is not a browser paint observation.

**Observed:** real fixture-child processes and framed Python-to-Node bytes,
logical fixture read calls (counted at the sole resolver), and copied JS
memory-pane readback. **Modeled/injected:** publication pointer change (only
a selector assignment, no watcher or real publisher), stock lineage, wrapper
and recipient facts, waits and closure. This demonstrates no automatic read
in this rehearsal, not how an installed publisher or UI reacts. No Memory,
MCP, OpenCode, live recipient, PREP, browser, deadline wiring, native launch,
protected receipt custody, cold start, or defaults are exercised. No runtime
authority is minted by the fixture hashes or result.

## Expected golden versus independent execution evidence

For the exact candidate, compare **all raw stdout bytes including the final
LF**, with no trimming, reserialization, locale formatting, or newline
normalization: 3,169 bytes, SHA-256
`3af78d6abf51e638e5ef48b565ca56e7e658b02d058619906e0bd99bb76acc12`.
A correct pasted copy without a separate observer record earns only
“matches fixture,” never “fresh rehearsal.” An independent observer binds
reviewed source and fixture pins to their exact fresh invocation, isolated
workspace, actual installed Node/Python executable identities and versions,
observed UTC, exit and stderr disposition, and original stdout length and
SHA-256. Keep that observation separate from the deterministic receipt;
unknown or incomplete observations do not prove a replay or a native outcome.

For an independent fixture, import `checkSyntheticObservation(frame, phase)`
to exercise exact scope and malformed-frame controls without granting any pane
or process authority. `rehearsed(sourceRead)` is the synthetic input seam for
call counts and transport faults; injected sources report no claim about
Python-child counts. Neither export is a deployable reader or a runtime policy.
