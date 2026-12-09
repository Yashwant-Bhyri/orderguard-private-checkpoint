# Independent Round 8 check
Dec 7, 2026, 01:17 Shenzhen. Scope: isolated synthetic Memory adapter. No production or Goal files changed.

Exact focused command:

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_trusted_adapter_sim.py
9 passed in 0.18 s
```

Independently checked the knowledge-time edge with an inline Python run in the same offline environment. Using the existing synthetic fixture, appended the action request but not the source frame; rendered and captured at watermark 1. Added the otherwise matching frame at watermark 2. Both rendering and delivery records referencing watermark 1 were rejected with “referenced prefix lacks the matching persisted request and source frame”; neither appended a row. A fresh render and observed delivery using watermark 2 succeeded; sequence advanced to 3 and the store's verification passed. This tests a late-arriving matching frame, not a foreign or permanently absent frame.

The prior foreign-prefix repro is covered by the focused suite. A matching earlier valid prefix after reopen is accepted by the suite. The sidecar revalidates the local chain and scans the prefix before receipt append; it is a prototype full scan, not a measured scale-ready receipt path. The actual OpenCode hook smoke was not run; Goal reported package and egress-control requirements were not established. No live provider or credentials used.
