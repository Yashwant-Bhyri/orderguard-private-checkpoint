# Read evidence at the enrolled writer frontier

The optional MCP tool `read_current_memory_evidence` answers one narrow question: **what evidence does the currently committed local writer frontier support at this effective tick?** The caller supplies `claim_key` and `valid_at`, never the knowledge cut, writer, manifest, or scope. Use [compare_memory_evidence](EVIDENCE_COMPARISON.md) for explicitly historical cuts; its static export can still describe the past when current evidence is unavailable.

## Experimental operator enrollment

Set absolute paths in the **MCP server process** and use the normal `python -m orderguard_mcp` stdio entry:

| Variable | Meaning |
| --- | --- |
| `ORDERGUARD_MEMORY_EVIDENCE_WRITER_DB` | Active native Memory SQLite source log for a single enrolled scope. Must be the real writer database, not a copy, export, or acknowledgement file. |
| `ORDERGUARD_MEMORY_EVIDENCE_WRITER_STREAM` | Expected immutable writer-stream ID; do not reuse an ID after resetting or replacing a writer. |
| `ORDERGUARD_MEMORY_EVIDENCE_SCOPE` | The one expected source and publication scope. |
| `ORDERGUARD_MEMORY_EVIDENCE_PUBLICATION` | Atomically replaced projector manifest, in the same trusted directory as its closed export. |

With neither path set, the new tool is not registered; partial enrollment fails closed. The writer is opened read-only with SQLite's normal committed-transaction semantics, including visible committed WAL frames. The first committed `Memory.add` row must have ID `orderguard/writer-enrollment/v1`, kind `memory-writer-enrollment-v1`, `origin` equal to the expected scope and a JSON body with exactly `scope` and `stream` matching the configuration. This header is part of the writer's native hash chain. Use a separate writer journal per scope and append only. Do not try to retrofit a header into existing history or treat the last row's timestamp as the knowledge cut.

The **separately enrolled projector** must replay a verified writer prefix in the same scope and commit sequence, write a closed immutable SQLite export with the existing v1 evidence catalog and exact coverage through that sequence, then atomically replace this manifest:

```json
{
  "schema": "orderguard.memory.publication/v1",
  "scope": "fictional/archive/north",
  "stream": "writer/north",
  "through": 3,
  "source_head": "<64 lowercase hexadecimal characters, native writer chain head at through>",
  "export": "generation_3.sqlite",
  "export_sha256": "<64 lowercase hexadecimal characters>",
  "catalog_id": "catalog",
  "catalog_sha256": "<64 lowercase hexadecimal characters>"
}
```

A manifest is at most 8 KiB; export must be a simple filename in the manifest directory. The operator trusts that host directory and controls who can change it. The projector is responsible for original source retention, complete verified replay, fsync, and publication; no publisher is installed by enabling the reader. Pinning bytes does not verify projector identity or prove that its interpretations or declared dependencies are semantically exhaustive. Do not make this experimental route reachable by untrusted clients or place live records in its enrollment. The read path does not verify the entire source hash chain on every read, support publisher rollback or distributed writers, or establish tenant authorization, source signatures, or power-loss behavior.

## Results

```json
{"claim_key":"stored_count","valid_at":12}
```

The server samples the writer's committed native sequence/hash in a short read transaction, then checks the independent manifest agrees in scope, stream, sequence and hash. It reads the bounded closed export and requires the exact catalog cut. It samples the metadata again before returning; a detected change discards any buffered proof. A result labelled `EVIDENCE_RESOLVED` is valid **as of the sampled writer frontier** and effective tick, not response time. The journal can advance immediately after the last observation. No transaction spans the source and projector stores and this route assumes the enrolled writer is monotonic; it is not a defense against a malicious host rollback. The tool is read-only and every result has `authorizes_action: false`.

An absent writer or publication, mismatched enrollment/hash, ahead or lagging sequence, missing evidence, invalid pins or observed race returns a reason and `evidence: null`. Never substitute a previous publication to answer a current question. In particular, a writer may commit a correction before any detached acknowledgement is written: the next successful source sample still sees the actual commit. Historical inspection can continue under its distinct static pin policy.

## Test locally over stdio

```sh
PYTHONPATH=python python -B -m unittest discover -s python/tests/memory \
  -p test_mcp_current_evidence.py -v
```

The synthetic suite exercises the real stdio tool, committed WAL without any detached acknowledgement, preserved historical proof, stale/ahead/wrong-generation states, and exact recovery after projector publication. It also deterministically moves the writer or swaps the manifest at the resolver seam, after buffering a valid proof, to check that the proof is withheld. These instrumented races are not process-kill, throughput, or deployment evidence.
