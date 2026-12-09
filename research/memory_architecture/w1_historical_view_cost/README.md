# C01 historical lookup: rebuild for each question or keep the existing view open?

**Recommendation:** Building a fresh view is inexpensive for one local human query on these small synthetic logs. For a batch of questions about **exactly the same** authorized book, commit frontier, source membership, seen-at cutoff and immutable image, keep that verified view open until the batch ends. There is no evidence here for a persistent cache or an index service.

Each run went through the unmodified `w1_historical_evidence_read/historical.py::open_view` (native prefix chain verification + scope/time filtering + physical SQLite FTS5 build). Actual `orderguard_memory.librarian.answer` searched and rendered up to 8 documents per question, then reopened the first rendered ID when present. A deterministic callback supplied the words and next read; no model was called or evaluated. The fifth question deliberately matched nothing. The shortlist IDs, opened source IDs, steps **and complete rendered prompts** matched on every fresh/reused question for five paired rounds at each size, including the miss. This measures reuse of a read-only store, not reuse of answers.

| Native prefix rows | Eligible rows | Closed image | Prefix text inspected | Build once, median | Median query on reused view | 5 questions, build each time | 5 questions, reuse 1 view |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 256 | 182 | 253,952 B | 49,091 B | 3.4 ms | 0.12 ms | 17.9 ms | 4.0 ms |
| 2,048 | 1,456 | 1,298,432 B | 393,063 B | 24.9 ms | 0.46 ms | 128.2 ms | 26.8 ms |
| 4,096 | 2,913 | 2,457,600 B | 786,254 B | 49.4 ms | 0.78 ms | 248.0 ms | 52.2 ms |

At the largest size the five-round session range was 245.8–259.2 ms fresh vs 50.7–55.5 ms reused. Five-use reuse avoids four builds but **does not speed up the first build**. An image one byte over 12 MiB returned `IMAGE_BOUND`; a requested 4,097-row frontier returned `INVALID_PREFIX_PIN`. These rejection controls check preflight bounds, not how a hypothetical larger valid deployment performs. A threshold is not a capacity result.

## Reproduce

From this directory run `../../../.venv/bin/python -B measure.py`. The captured run denied network and filesystem writes at process level. Native `Memory.add` generated short fictional rows into in-memory SQLite; each image includes 12 extra post-frontier rows, a second book and not-yet-visible timestamps. Fixture creation and equality hashing were excluded from the stopwatch. We alternated arm order over five rounds after one untimed two-arm warm-up. Setup includes deserialization, validating the native prefix against its caller-supplied pin, applying the caller-supplied membership and building the scoped physical index; the trustworthiness of that caller is not inferred. Query time includes the deterministic scripted librarian render/open (not model time); session time includes closing the view. Ordered queries are intentionally identical across arms. `observed.json` provides platform, versions, raw nanosecond observations, eligible text sizes and reader output digests.

One process, preloaded bytes + pins, one laptop, uncomplicated short texts and selective queries. No cold filesystem, pin procurement/authentication, cold imports, external model, concurrent operators, long documents, pressure under gateway work or production latency SLO was measured. No extrapolation to 90k/900k rows or caching across processes/pins. If the active authority/cutoff/image changes, discard the view; preserving a historical session neither authorizes new actions nor proves currentness.
