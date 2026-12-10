# Optional semantic ranking with the same fixed candidates

The local model is a **shadow comparison**, not a new context route. It and the previous lexical/alias heuristic receive exactly the same host-enrolled, already scope/channel/time-filtered candidate pool from one fixed `recent` or `linked` arm. Candidate generation, reference packing, item limits, and canonical feed-array byte caps are unchanged. The only model input is the synthetic enrolled need plus candidate IDs, topics, and short descriptions. No source-reference field, source opening, raw transcript, graph links, ground truth, user identity or mandatory notice enters that request. The approved corpus itself must contain only authored synthetic descriptions, not user or production records.

Responses are ordinal IDs, not confidence scores, permission, a replacement receipt, a mandatory priority, or delivery. Duplicate/nonmember IDs, extra fields, overlength/truncated output, unsupported native results and timeouts are not salvaged. A valid empty list is an explicit abstention with normal precision/recall accounting; a technical unavailable/refused arm has **null** metrics, not synthetic zeros and not fallback to heuristic. The heuristic's actual independently produced result remains visible in those cases.

## Optional exact local setup

The Mac runner owns a new disposable Ollama 0.40.18 daemon and subprocess tree, not your existing Ollama app. It pins the installed executable, the exact already-installed Qwen3 manifest bytes, and the model digest reported by native `/api/tags`; the API digest is distinct from the manifest file SHA. It points the daemon at the existing model store read-only, disables cloud and pruning, and has no configured credentials, downloads, providers, or installation path. The API client only uses the experiment-approved literal `127.0.0.1` port, without proxies/redirects. The daemon/runner subprocess tree is under a kernel sandbox with no nonloopback network or writes outside its disposable directory. Native runner communication needs dynamic loopback ports. An actual nonloopback socket probe must fail with EPERM before startup. Loopback/installed pins are not protections against a hostile local administrator.

Independent pinned experiment file, in addition to the earlier corpus, enrollment, and links pins:

```json
{"schema":"og.memory-optional-local-ranking.experiment/v1",
 "corpus_sha256":"EXACT_CORPUS_PIN","enrollment_sha256":"EXACT_ENROLLMENT_PIN",
 "links_sha256":"EXACT_LINKS_PIN","arm":"recent",
 "model":{"name":"qwen3:4b","sha256":"359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7",
          "port":49154,"timeout_seconds":75}}
```

Set `model:null` to get a portable, intentionally unavailable model arm without any model call. Allowed fallback only if independently enrolled and already present: `qwen3:0.6b`, API digest `7df6b6e09427a769808717c0a93cadc4ae99ed4eb8bf5ca557c90846becea435`. There is no automatic model fallback. Local launch requires the exact macOS installation; a direct CLI call without the isolated launcher does not call an existing local daemon. The experiment accepts at most 12 roles; an individual model ranking requires at most 16 cards and 4,096 compact UTF-8 input bytes. Larger fixed pools abstain without downsampling. Each per-role request has a 5–120 second subprocess wall bound, no automatic client retry, and at most 192 generated tokens. A canceled request is not a claim that daemon execution was synchronously canceled.

```sh
PY=/path/to/pinned/python
"$PY" -B -m research.memory_optional_local_ranking.launch --port 49154 --model qwen3:4b -- \
  "$PY" -B -m research.memory_optional_local_ranking.cli evaluate \
    --corpus CORPUS.json --corpus-sha256 EXACT_CORPUS_PIN \
    --enrollment ENROLLMENT.json --enrollment-sha256 EXACT_ENROLLMENT_PIN \
    --links LINKS.json --links-sha256 EXACT_LINKS_PIN \
    --experiment EXPERIMENT.json --experiment-sha256 EXACT_EXPERIMENT_PIN \
    --gold GOLD.json --gold-sha256 EXACT_GOLD_PIN
```

Use `route` without gold. As before, gold loads only after predictions; it measures eligible material outside the chosen window as a genuine miss. Output is an optional suggestion with no message, source wrapper, write or action. Model order may drift across systems or repeated runs; no repeatability is assumed from fixed settings alone. Ranker mistakes on synthetic descriptions can still be valid JSON; the schema is not a quality filter.

## Gate

Portable parser/CLI control (no model):

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  "$PY" -B -m research.memory_optional_local_ranking.verify
```

On the pinned Mac installation:

```sh
"$PY" -B -m research.memory_optional_local_ranking.launch --port 49154 --model qwen3:4b -- \
  "$PY" -B -m research.memory_optional_local_ranking.verify --actual-model qwen3:4b
```

The narrow smoke test compares candidate and reference caps, old heuristic output, absence of unauthorized fields, known malformed/wrong IDs, exact local digest, and one actual understandable model result. A separate independently frozen synthetic corpus is needed to discuss relevance, and none of this is held-out human validation, production ranking, deployment, or authority. No mandatory decision or stock default is changed.
