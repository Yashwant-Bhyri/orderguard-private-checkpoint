# W1 Memory: what a correct answer means

**Decision:** Give the reviewer several precisely named reads, not one “smart” `as_of`. Rankers can propose passages. Nothing about a high rank, a frequently repeated claim, or even an exact quote establishes a current permission, a completed fill, or completeness of an answer. This is a design and falsification record, **not** an implementation certificate. Based on local PRD C06 (Memory), with C02 (Authority), C05 (What happened), C09 (Time) and C10 (Telling) at the boundaries. Human owner, paper examples only.

## Start from the owner's questions

| Who needs what? | Correct product output | Failure the owner would notice |
|---|---|---|
| Owner: “Why did you tell me this on Tuesday?” | Original archived rendered payload, report ID, cited versions and observation cut. List any later correction separately. Distinguish prepared, sent and delivery-confirmed; do not assert a human read without separate evidence. | A fresh reconstruction looks better than what the owner actually received. |
| Reviewer: “What constraint applied Tuesday, and could the reviewer have known it?” | Time of applicability **and** observation cut, scope, author role, version and any unresolved inputs. Separate *available raw* from *accepted projection*. | Backdated information makes an earlier decision look negligent; an agent's paraphrase becomes the owner's instruction. |
| Reviewer: “What must still be done across this book?” | Open obligations/reservations with exact evidence and coverage for the relevant keys, ranges, sources and heads. Missing data is named; absence isn't inferred from retrieval silence. | Missing one item through a stalled source is reported as “nothing open.” |
| New agent: “Where is the evidence?” | Scoped occurrence, exact byte range and digest, extraction/version, field relation, and any transformation with its inputs. Search is allowed even when a decision is blocked. | An unchanged amount points to a correction notice containing only the new date. |

## Pass 1: propose the tempting small interface; break it

**v0:** `answer(book, question, as_of) -> value, source_id, confidence`. It loses even with perfect search. Hold the query and corpus bytes fixed while a previously logged correction is filed. The answer changes; the caller cannot tell whether it asked about the world as understood today, as projected then, or what was sent. A single source ID also cannot justify a row inheriting its amount from one source and its date from another.

**Observed on the legacy API:** `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=python python3 -B research/memory_architecture/rms_baseline_probe.py` (fork HEAD `28714a04`, exit 0, report only). Both raw source IDs were present and the chain verified before **and** after the filing. For the identical source-time cutoff `2026-08-20T23:30:00Z`, the due date changed from September 2 to September 18. The USD 12,740 amount did not change: its quote was in the original invoice and **not** in the row's reported correction source; the explanation reported zero dependencies. The first read was captured by the probe, not an archive. This is not evidence the earlier answer was false, nor evidence that Memory archived or delivered either answer.

## Pass 2: replace “what do we know?” with a typed question

| Proposed read | Inputs and evidence returned | What the caller must not infer |
|---|---|---|
| `source_available` | Scope, receipt/commit cut, occurrence or query; exact source bytes, observed time and receipt watermark. | File present ≠ meaning extracted or operative. A signed record is still scoped to its issuer's role. |
| `projected_at` | Scope, effective instant, observation commit cut, schema/reducer version; return typed cells with per-field evidence and cut of accepted work. | Effective is when a claim applies; published/received is when a source appeared/arrived; accepted is when the projection acquired it. A current reducer replay is not what old software actually returned. |
| `restate` | Same effective instant, later explicit commit cut; return corrected cells and supersession links. | Never overwrite either the old projection history or an old report. Contested observations may yield a set/conflict, not a single “truth.” |
| `report_record` | Scope, report ID; exact rendered bytes, content digest, input snapshot digest, template version, sent/delivery evidence **if available**, correction links. | An archived draft is not a sent report. A sent report is not proof it was delivered or read. Missing archive means unknown, not “regenerate it.” |
| `decision_evidence` | Typed action-review intent and authorised read scope; return proof status, source-head vector, evidence refs, coverage and freshness, and deterministic blocker(s). | Evidence packet is not an order, reservation, signed policy, receiver receipt, or permission. The independent RMS must revalidate heads and reserve atomically. |

Use server-issued comparable cuts (or an explicit vector and consistent-cut rule across stores); wall clocks alone do not order ties. Exact atom = scope + source role + occurrence ID + revision/digest + encoding + half-open byte range. A derived cell adds extraction version and typed relation (copied, converted by rule, superseded, disputed). Require a versioned mapping for parsed numbers or units; a matching substring by itself is not evidence that the selected value is the *right* field. Content-address bytes for storage; never equate physical deduplication with identity, authority, or independent corroboration.

For every decision question return independent dimensions: **value** (found / unknown / disputed), **coverage** (complete / incomplete for a named domain and cut), **authority** (evidence class, not model probability), and **freshness** (bound heads and age for this use). Example: “USD 12,740 from invoice #1; the receipt feed is behind; the open total is unknown” is more useful and safer than discarding the entire answer or guessing an account balance. In this contract “complete” never means an unbounded statement about the real world.

## Paired falsification deck for the independent tester

Keep all inputs fixed except the listed change. These are proposed product gates, not claims that the current implementation passes.

| Pair | A → B: only change | Expected difference (and expected equality) |
|---|---|---|
| P1, two clocks | File a correction after cut c1; ask about the same effective day at c1 versus c2. | c1 stays original; c2 shows corrected date; unchanged amount retains original anchor in both. Raw availability can be equal. |
| P2, report | After report r was sent, file one correction. | r's bytes and send status are identical. Restatement changes; correction is linked via a separate record. If no send receipt exists, only report preparation may be claimed. |
| P3, authority | Same words (“raise the cap for Book A”), same author; change casual chat to a verified signed amendment from the scoped grantor. | Both occurrences may be retrieved. Only the latter is eligible input to the independent authority reducer, subject to effectiveness, supersession and revocation. Replace with a valid signature for Book B: no Book A authority. |
| P4, corroboration | Add 20 paraphrases all descended from one unverified claim. | Discovery may improve; independent support count remains one root, authority unchanged. One unrelated measuring source changes support, not permission. |
| P5, silence | Identical empty result; all required partitions delivered through cut versus one missing partition. | “Zero open duties in the defined book at this cut” only in A. B returns unknown with the specific gap. Known facts can still be displayed. |
| P6, rows never cited | Insert a **new** matching obligation not in last answer's dependency list. | As-known old total stays fixed; current total changes. Invalidation must watch membership predicates/ranges, not just the previous returned rows. New row in a different account must not invalidate semantic value or leak into output. |
| P7, actual outcome | Same model text “done”; in B add a verified final receipt for the matching scoped transaction, units and state. | A stays pending/unknown; B may reflect the actual verified lifecycle. Partial fill must remain partial, never “completed” by the note. |
| P8, compaction | Same focal packet, increase unrelated filler past token budget; then increase **mandatory** proof items beyond it. | In the first case continue with identical checks. In the second return an explicit bounded blocker or use a verified deterministic side channel; never silently drop an operative duty. |
| P9, scope | Same byte string and document key occur in two books. Remove the caller's access to B while retaining access to A. | A answers still work. B's bytes, IDs, counts and diagnostics cannot appear in A's response; “not visible” is not proof that B has no entry. |
| P10, races | Revoke between checked read and synthetic reservation, versus after the reservation commit. | Exactly one independent order of events must be demonstrable. Pre-commit revocation blocks new admission; historical evidence of a prior reservation cannot be rewritten. Reconciliation is still required independently. |
| P11, valid quote, wrong referent | One sentence contains “old ceiling 8%; new proposed ceiling 9%.” Choose the second span instead of the first. | Exact bytes verify in both. Typed predicate/authority must reject using a proposal as the operative ceiling. Unknown is better than silently promoting 9%; current signed 8% remains effective if otherwise valid. |
| P12, drift vs. policy | A book's 30 daily changes sum to the same final state as one abrupt change. Signed policy is unchanged in both. | Deterministic hard-state calculation agrees at the end; path-sensitive drift alerts may legitimately differ. An alert asks for evidence/review, not automatic restriction removal or execution. |

**Utility controls:** A clean, in-scope, current signed amendment retrieves its exact text; a fully covered empty answer returns zero; an ordinary proof packet within budget continues to RMS; a complete partial lifecycle reports the exact residual. Hold-all and return-every-document both fail product gates. Measure useful exact answers conditional on externally verified complete inputs, unsupported definitive answers on incomplete inputs, and whether the stated missing input would actually resolve the block. Report paired counts and denominators per case, not only a weighted average.

## Pass 3: distinguish available, presented, sent and seen

**Counterfactual twins (invented, design test):** The corrected invoice applied on day 2, was received on day 4 and accepted into a projection at commit 80 on day 5. Both runs make a model request at commit 81. In run A the ordinary post-compaction request actually contains the corrected 18 September date and its anchor. In run B the builder accidentally sends a stale summary saying 2 September. The raw log, head, projection, policy, request time, and later owner report “invoice reviewed” are identical. Only the transmitted model-facing packet differs. A query of accepted facts must return 18 September in **both**. A query of evidence presented to the model must return the anchored correction in A and the stale statement (as a statement, not authoritative evidence) in B. We cannot infer internal attention, reading or belief in either run. Re-running the current packet builder will not answer this test.

**Minimal interface amendment:** add `presented_to(run_id, step_id, scope)` → captured ordinary request digest, exact scoped evidence manifest or permitted bytes, serialization version, truncation status and transport receipt class. Capture at the last observable outbound boundary, after templates/compaction, not at an upstream proposal. Where instrumentation only captures the proposed packet, label it **prepared**, never **transmitted**; if bytes/manifest were not retained, the answer to “was the corrected date presented?” is **unknown**, not “no”. An upstream transmission receipt does not attest what a downstream provider ultimately included. This records evidence supplied to a step, not model private reasoning. Separately archive the owner report as above: even indisputable model exposure says nothing about what was sent to the owner.

**Impossibility witness for absence:** Two worlds share all visible records, including no open duties for book A and complete position data. In one, the unreceived duties partition contains no row; in the other, it contains a signed, unexpired obligation. The reader observes identical bytes in both. Any definitive “zero open duties” or exact total has to be wrong in one. Return an unknown total, the missing partition/head, and any still-verified facts. An independent completion marker for the exact domain/cut separates the worlds; rereading the same incomplete index ten times does not.

**Minimality check:** Remove calibrated model confidence entirely and every listed user capability still survives; it is optional for ordering candidate texts. Remove the actual exposure receipt and the two run histories above become indistinguishable, so answering “what did that step receive?” is impossible. A globally sequenced wall-clock total order is also unnecessary if independent per-source heads and their causal dependencies are bound to a consistent snapshot; a bare vector of unrelated head values is *not* sufficient. These distinctions constrain effort: instrument the packet boundary before investing in a more sophisticated semantic score.

## One small independent experiment: membership and scoped physical duplication

The code below is a deliberately tiny illustrative model, not the candidate gate or independent acceptance oracle. Run from the end of this file using the extraction instructions below. It tests the logical insufficiency of row-only invalidation and shows that identical payload bytes need not share book-level identity. It does **not** prove durable replay, distributed cut consistency, role verification, or release readiness.

```python
from hashlib import sha256
from sqlite3 import connect

db = connect(":memory:")
db.execute("create table duty(book text, id text, seq integer, amount integer, payload blob, primary key(book,id))")
def add(book, i, seq, cents, payload):
    db.execute("insert into duty values(?,?,?,?,?)", (book, i, seq, cents, payload))
def rows(book, cut):
    return dict(db.execute("select id,amount from duty where book=? and seq<=? order by id", (book,cut)))
def digest(book, i):
    return sha256(db.execute("select payload from duty where book=? and id=?", (book,i)).fetchone()[0]).hexdigest()
add("A","X",1,700,b"owe 7")
old = rows("A",1)
add("B","X",2,700,b"owe 7")
assert digest("A","X") == digest("B","X") and rows("A",2) == old
add("A","Y",3,200,b"owe 2")
new = rows("A",3)
assert rows("A",1) == old and new == {"X":700,"Y":200}
assert all(new[k] == old[k] for k in old) and sum(old.values()) != sum(new.values())
print("A@1=700 A@2=700 A@3=900; 1/1 previously cited row unchanged; same payload, distinct books")
```

Reproduce in fork: `awk '/^```python$/{p=1;next} /^```$/{if(p)exit} p' docs/rms/memory_cell/02_FIRST_PRINCIPLES.md | python3 -B -`.

## Decision to hand to engineering

Implement **P1 + P2 + per-field anchors** before a smarter retriever. Preserve existing source-time interfaces under their existing semantics; use separately named reads or an explicit mode instead of changing the old family implicitly. Give the independent assessor the *questions and expected observable guarantees*, not candidate reducer code; capture negative controls, restart behavior and actual rendered bytes. After that test P5/P6 (domain completeness and membership) before treating an aggregate or absence as operational evidence. Add symbolic multiscale drift, embeddings or clustering only as a comparative navigator with a fixed evidence budget and separate false-alarm/miss measures. No similarity threshold or model trace should set an authoritative number, create a mandate, count replicas as independent support, settle a fill or declare coverage closed.
