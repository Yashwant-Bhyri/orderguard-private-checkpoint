# Can Memory learn a new kind of evidence without editing what it used to know?

**Yes for this small paper example, without a trained model.** Initially the reader knew how to retrieve a desk observation. A new document then arrived: a fictional custodian's declaration. The useful new question was “Where did this source declare settlement, and did it later withdraw that declaration?” It was **not** “Did the money settle?”

At event 4, book A’s source declared settlement for the paper reference. At event 7 it explicitly withdrew its own declaration. The new view returns the original quote for a request pinned at event 6 and the withdrawal at event 7. A copy of the first form pasted into chat does not become a custodian declaration. Book B uses the same reference and document IDs, but its own declaration is unchanged. An eligible-looking document with a nonexistent supporting occurrence is not published. An unresolved competing lineage produces an ambiguous result, not an invented winner.

## What was built and measured

- The base journal stores each occurrence’s original bytes, digest and scope. The already-supported read returns the scoped desk observation. That code is not amended by the proposed rule.
- A **deterministic proposer** recognizes a previously unseen document form in a predeclared, fixture-only grammar. It suggests two source-attribution tags, exact UTF-8 sentence offsets, a dependency on the prior scoped observation and, for a withdrawal, an explicit link to the earlier declaration. It does not invent a usable grammar for arbitrary documents or authenticate an issuer.
- The promotion gate checks the declared use case against a public, pre-frozen ten-event corpus. Old reader: **unsupported** on all nine new queries, not nine wrong economic decisions. Candidate reader: **six exact quoted answers, three explicit no-matches** within the recognized catalog. Five separately authored-in-fixture expectations for the existing reader still match. All **44 prior base snapshots** (two books × two references × eleven cuts) reproduce; full source-journal digest is unchanged. A candidate that changed a single previous base answer was rejected even when it answered all nine new queries correctly.
- Successful promotion writes only a versioned, standalone [candidate view](observed/candidate-view.json), containing four derived rows. Reopening a historical cut with this **new** view is retrospective interpretation, not evidence anyone saw this interpretation then. Base journal, roles, authority and reader remain untouched. The historical sequence here measures when input became known; it is not an effective-date or trusted-venue-time model.
- **The simpler option ties.** An on-demand scan using the same deterministic format and dependency checks got the same 9/9. There was no demonstrated accuracy, latency, cost or scalability advantage to persisting the index. Start with the parser if these notices follow a stable format; retain a shadow index only if a future realistic workload pays for its complexity. The scan shares the parser, so it is an implementation-cost baseline, not independent semantic validation.

## Replay

From this directory, Python 3, no installs, GPU, network, credentials, endpoints or live economic writes:

```sh
python3 -B experiment.py
python3 -B -m unittest -v
# Optional: writes to a NEW empty-path candidate directory only; never overwrites a previous version.
python3 -B experiment.py --new-candidate-dir another-candidate
```

[Sealed toy corpus](frozen/) · [promotion decision](observed/report.json) · [14 regression controls](observed/unit-results.txt). The study manifest was pinned before writing the candidate (`22428d9c…d57f70c`). All case authorship, templates, labels and tests belong to this public development fixture; no hidden-test inputs or claim of generalization. The role string is fixture metadata, not a signature. “No source” means no supported source at the requested cut in this finite catalog, not proof that nobody settled or declared anything elsewhere. New roles, formats, contradictions without explicit lineage, authentication and prospective evaluation on genuine novel document families remain separate work.
