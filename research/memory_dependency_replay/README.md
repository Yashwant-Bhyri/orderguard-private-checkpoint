# Full-replay oracle for query dependency invalidation

This reference tests **whether a recorded query result needs to be re-read**, not how evidence should be ranked. A prior empty result depends on a scoped query, even when it contains no source pointer. An event with the same key, occurrence ID, valid interval, and exact text in another scope cannot satisfy that dependency. A matching new event in the target scope can. The effective clock can remove the match without a new committed row.

Inputs declare a **complete synthetic** committed log. Matching uses predeclared typed scopes and keys, not semantic judgments. For each query, the reference scans all events in the pinned commit prefix and selects the active rows at the effective point using `valid_from <= point < expires_at`. The output hashes the query identity and full active result; it keeps the commit/effective cut in the receipt but does not infer invalidation simply because a clock changed. A correction or expired source's exact earlier bytes remain accessible in its old receipt. In a real system, an unavailable or incomplete proof source must not automatically become an empty result.

| Step | Target state | Target invalidated? | Unrelated scope invalidated? |
|---|---|---|---|
| Prior cut `1@12` | Empty | Initial observation | Initial observation |
| Foreign look-alike `2@12` | Empty | No | No |
| Relevant commit `3@12` | Resolved with occurrence `case-17` | Yes | No |
| Clock `3@19` | Resolved with same exact bytes | No | No |
| Clock `3@20` | Empty | Yes | No |

`known_through@effective_at` separates observation order from the event's applicable time. The CLI captures the first exact receipt against the short initial prefix and replays it against the full future log at the original cut. The unrelated scoped result digest remains constant across all cuts; its newer receipts have different evaluation clocks. The report includes exact source bytes as base64 and SHA-256.

## Reproduce and compare

```sh
python3 -B research/memory_dependency_replay/oracle.py
python3 -B -m unittest discover -s research/memory_dependency_replay -p 'test_*.py' -v
```

A later incremental candidate can be tested against the per-step material digests and invalidation deltas independently of its index or scheduling strategy. This oracle does not verify a candidate, runtime, publication-lag behavior, cross-tenant access controls, scale, authority, or quality of learned decisions. It makes no changes to installed software.
