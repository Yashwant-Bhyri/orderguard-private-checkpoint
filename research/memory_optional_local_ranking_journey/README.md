# Frozen local-ranker comparison: controlled input, incomplete results

The two arms saw the same eight authorized synthetic editorial records per reader. The output cap was the same three reference objects and 185 canonical UTF-8 reference-array bytes per reader. The no-overlap check verified both analogy topics and descriptions share zero substantive content tokens with their corresponding tasks. [The preregistration](PREREGISTRATION.md) fixed the three positives and the no-useful contrast case before model output, and four input byte pins keep that fixture and its labels unchanged.

| Ranker | Useful refs | Useful refs missed | Irrelevant refs | Ref-array bytes across three readers |
| --- | ---: | ---: | ---: | ---: |
| Fixed topical heuristic | 0 | 3 | 6 | 523 |
| Pinned local Qwen3 4B | 1 | 2 | 5 | 505 |

The local model surfaced the direct tombstone test, which the heuristic had ranked but could not pack at the chosen cap. It ranked the museum and dry-dock analogies sixth and fifth for their intended readers, too low to be returned. It ranked all eight candidates even for the no-useful contrast task and returned two irrelevant refs rather than abstaining. An exact repeat on the same started model produced the same statuses, ranked IDs and packed refs for all three roles. This is one paired repeat, not general determinism or proof the model understood or acted on any item.

The ranker returned strict allowlisted ID-only JSON, not confidence scores or executable text. The offline protocol check accepts an empty ordered list as a true abstention; it refuses prose, numeric IDs, duplicate IDs, extra score fields and a foreign ID. The unsupported model enrollment is refused before comparisons. A portable run without the model leaves local metrics null, not zero. In the actual run, each role's reply came from the checked local model and passed protocol guards, but the contrast role did not abstain. Fixture bytes submitted as descriptions contain no real records or private content; denied scopes and reserved required content are not candidate material. Nothing was shared or sent.

Portable replay from the assembled checkout on repository macOS fixture Python:

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_optional_local_ranking_journey.runner > "$out"
cmp research/memory_optional_local_ranking_journey/observed-portable.json "$out"
```

Actual local comparison (only with the preinstalled reviewed Ollama binary and exact model files; no fallback download or remote provider):

```sh
python -B -m research.memory_optional_local_ranking.launch --port 49154 --model qwen3:4b -- \
  python -B -m research.memory_optional_local_ranking_journey.runner --local-port 49154 --repeat
```

The disposable launcher used kernel loopback isolation and read-only access to the existing pinned model store, not the user's normal service. The API tag digest and installed manifest file digest are different and both are recorded for distinct purposes. The actual capture used the same byte-exact ranking, backend and CLI modules as the assembled change; a later launcher patch changed signal/child cleanup only. Ref bytes do not measure full-text context or model cost. This result does not justify automatic optional routing: an evidence/action-fit filter and measured abstention need a separately authored comparison.
