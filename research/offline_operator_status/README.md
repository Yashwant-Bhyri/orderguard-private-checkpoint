# Inert nonverified operator status model

A separate reference on 5343b8db846a94c6bd4e025f0bb214b2d214f816, following P2 Issue #1 #7626493139. It is not connected to the existing verified-only pane or any launcher. It only selects one fixed paragraph for the current display generation, never a verified card, action, acknowledgment, retry, process release, successor or teardown decision.

| Status | What the separate trusted ports must observe for this exact generation |
| --- | --- |
| Pending · current evidence unavailable. | Exact entire public wrapper evidence frame with one LF and observed EOF/exit 0 on the pinned wrapper instance; independently closed stock cohort; separate verified PUBLICATION_LAG with a later writer, checked prefix, unchanged publication pointer and no packet. |
| Evidence withheld. | Exact entire public wrapper evidence frame and observed EOF/exit 0; separately witnessed actual recipient exit 2, exact canonical generic refusal with no LF, zero accepted-ingress bytes; independently closed foreign cohort for that same recipient instance. Wrapper fallback never qualifies. |
| Fixed launch-failure wording | Exact complete public wrapper launch-failure frame (fixed code **and** text) with one LF and observed EOF/exit 2. This is an operational notice even when no child exists. It says nothing about evidence, closure, cleanup or what may be attempted next. |

Public output is either no view or a frozen plain data value with only tag p and the corresponding fixed text. No evidence spans, current values, history, internal codes or identifiers, raw records, diagnostics, controls, or claims about delivery are exposed. Wrapper exit alone and partial, noncanonical, contradictory, stale, foreign or incorrectly typed observations do not supply a view. Selecting a new generation or revoking the current one invalidates any untaken paragraph. Selection changes only what this model can return and grants no execution authority.

## What the model assumes, not what it verifies

The eventual integration must keep the owner, final-wrapper observer, independent stock-closure/lag observers, actual-recipient observer and independent foreign-closure observer in their respective trusted contexts. Only those adapters may submit immutable byte readback and authentic same-run opaque instance/receipt/seal references. They already need independent scope binding, actual reader and terminal observations, and verified lifetime/coverage evidence. The ports do not authenticate an external sender, derive lifecycle proof from an opaque object, check writer lineage or inspect any OS or runtime. Duplicate, reused or wrong-generation references cannot supply another authority inside this in-memory instance; restart/reload is outside scope. The status-specific attestations are a contract for injecting independently measured facts, not those measurements.

No DOM, browser, host, stock/native exchange, file state, custody, timing, lifecycle management or actual readback is wired here. No new public handoff, approval or default.

## Only new inert vectors

    node --test research/offline_operator_status/test_nonverified.mjs

The nine tests independently build exact public and child byte vectors, exercise each output and guard, and run no existing suites or runtime.
