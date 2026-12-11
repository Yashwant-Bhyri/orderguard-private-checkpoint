# Inert foreign-only transport admission and lifetime policy

This is a separate reference on bcf25e3e7039d9a25588611ea3184aba97c9554c, scoped to the transport-only foreign control in Issue #1 #7623887562. P2 #7623779583 found that the existing stock barrier correctly needs nine roles; stock witness, pickup, and System One are **structurally absent** in the foreign control. Do not fabricate these roles, model them as cancelled, or substitute this policy for the stock barrier. No change to stock source, tests or API.

## Admission before an epoch

A trusted caller supplies an independently attributed issuer reference and separately approved exact entry SHA-256 at construction. Only the admission port consumes separately authenticated manifest bytes and expected digest from that issuer. It binds the fixed foreign-only entry name, case kind and unique case ID, fresh exact run ID, entry hash, fixed topology hash, exact offered SHA/length, exact target-enrollment SHA, exact fixed raw refusal SHA, and independently expected offered and target scopes. Issuance consumes the case and run IDs, and beginning consumes the one-use reference. Neither the manifest nor the data alongside it authenticates its own pin. External issuer and intake authentication are prerequisites outside this module, not a signature protocol supplied here.

Both the offered frame and enrollment must be exactly canonical UTF-8 JSON with no LF and with the full fields used by the pending-unavailable recipient path. They have the same tenant, generation, review, job, notice, status and relevant bindings. The foreign book alone violates the recipient's independently pinned target. The unavailable frame carries no proof, value or current cut. Verified/historical variants, optional/fallback fields, noncanonical equivalent bytes, and arbitrary rehashing against a different external pin cannot substitute. These are in-memory schema and scope checks, not observed actual producer evidence.

## Physical reference model (chosen, not witnessed)

| Role | Parent | Session reference |
| --- | --- | --- |
| Launcher | Supervising owner outside this run | Launcher |
| Network-denial probe | Launcher | Probe (distinct) |
| Native host | Launcher | Native (distinct) |
| MCP tool | Native host | Native |
| Bridge | Native host | Native |
| Recipient | Bridge | Native |

No extra actor is allowed in this model. A different actual scoped topology, hidden descendants, or incomplete coverage blocks eligibility; there is no automatic allowlist expansion. The observed tool-role callback must bind the exact MCP and bridge instances, one fresh call reference, same run, and the full offered bytes by length and digest before a recipient observation can be admitted. Separate logical custody events are not OS child roles. The authenticated adapter must supply every attempt attributable to the same active run and exact owned MCP/bridge pair, including malformed attempts. A malformed first applicable report or any different second applicable report irreversibly blocks that cohort. Identical observation replay adds no call; stale epochs, wrong run IDs and foreign actor pairs are ignored before counting. This model cannot attest completeness if the real adapter filters or misses attempts.

The supervisor can freeze one refusal candidate only after an exact same-run recipient instance was reported reaped with exit **2**, full wire length/digest, exact target enrollment digest, zero accepted bytes, and raw bytes identical to the fixed no-LF generic refusal. A transcript, wrapper-only generic outcome, wrong stage, or exit code by itself cannot qualify. The separate coverage authority must match every applicable process instance (or independently prove a role never started after revocation), all reap evidence and the exact already-frozen offer; its fresh closure reference cannot also be a result or call. The seal asserts independently complete process/pipe observation and closed spawn boundaries. If proof is missing, it cannot be inferred from flags, logs, group absence or silence. This policy does not collect such evidence. Cancel first irrevocably drops the offer; only independently confirmed clean teardown permits a new authorized generation. A passed owner take returns only the fixed generic disposition, at most once; no scope, evidence, source or authority.

Ports and opaque references are assumed to come from their separate trusted contexts; no real host, subprocess, signal, stdin/stdio, browser, broker, file fixture, authentication, OS containment, cleanup, durable replay across reload/restart, or approval path is implemented. An eventual native mapping must independently verify process ownership, actual topology, visibility and exact same-run receipts. This does not authorize that work.

    node --test research/offline_foreign_supervision/test_foreign_barrier.mjs

Only the ten new inert tests. Synthetic frame/enrollment vectors are constructed in memory; no stock tests, external fixture, launcher or native host is run.

The narrow callback-cardinality review uses a separate set of seven inert tests:

    node --test research/offline_foreign_supervision/test_attempt_delta.mjs

It deliberately tests malformed applicable first reports (digest, length, call identity and a reaped bridge), irrelevant reports before and after an exact report, identical observation replay, a valid scoped refusal, and conflicting second reports before release. It does not run the earlier suite or any real observer/host.
