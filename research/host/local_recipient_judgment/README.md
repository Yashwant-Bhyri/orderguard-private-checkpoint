# Does a real offline reader follow the fresh excerpt?

A receiving process that acknowledges the right bytes did not necessarily reason from those bytes. This small, deliberately conflicting fixture tests a *separate* claim from the [native OpenCode delivery test](../scoped_recipient): how one pinned, local inference model answers when both a labeled current excerpt and historical context are in its input. It is not an OpenCode-to-model end-to-end test.

| Real judgment on these fixtures | History listed first | Current slot listed first |
|---|---:|---:|
| Fresh verified correction; uses the new value | 2/2 | 2/2 |
| No fresh verified excerpt; abstains | 0/6 | 6/6 |

In all six history-first failures the model returned the **old** number. This was not a parsing failure. Both 8→7 and 7→8 use the same two short public synthetic sentences, so the model could not always succeed just by choosing the sentence containing “corrected.” The history-first miss is a counterexample to treating model abstention as a freshness gate. It is **not** a reason to trust position as a fix. On a missing scoped read, omit an authoritative value before further interpretation; if showing a historical value, mark it as historical separately.

## What was actually run

Two temporary independent Memory databases and two stock stdio MCP sessions. In each, (1) read original, (2) commit a different writer correction and observe actual publication lag, (3) publish it and read the corrected answer. The existing JS selector admits source only against separately sampled writer head, sequence, claim, scope, cut, and bounded byte digest. A synthetic invocation ID joins the stock response to the ticket in this harness; native OpenCode call-ID binding was measured in the prior test, not here. The wrong-scope arm reuses an authentic resolved DTO against an intentionally mismatched ticket and must select no source; the no-read arm has no fresh result. Only selected excerpts and their two roles go to inference, never the ticket, expected answer or gate reason. Historical excerpt remains visible even when no current proof is admitted, intentionally unlike a production fail-closed display.

Four states × two correction directions × two input orders = **16 stateless chat requests, 8 different model inputs**; the three denial causes *deliberately share the same model prompt* for each direction/order. These rows are not independent accuracy samples. Every request starts with a fresh two-message conversation; cached model weights or prompt prefixes may be reused by the local engine. All input labels and this grader were fixed before the matrix ran. Output must contain exactly one JSON integer count or null. Missing/extra fields, duplicate keys, malformed and truncated outputs cannot score as a correct abstention. The grader does not interpret explanations or inspect hidden reasoning.

## Reproduce locally

From the repo root and an existing Python environment with the project's MCP dependencies:

    python -B research/host/local_recipient_judgment/run.py > /tmp/og-judgment.json
    diff -u research/host/local_recipient_judgment/observed.json /tmp/og-judgment.json
    (cd research/host/local_recipient_judgment && python -B -m unittest -v test_grading)

Requires Node and an **already installed** Ollama 0.40.18 daemon listening on **127.0.0.1:11434**, Qwen3 0.6B with the manifest pinned in the runner and the local blobs in the default Ollama location. The harness verifies the tag, hashes its resolved manifest, GGUF weights and supporting layers on disk, checks the loaded model digest after inference, and sends stateless JSON requests to the literal loopback address. No redirects, proxies, pull, generic URLs, keys, tools, or hosted provider fallback. It does not change the existing daemon's settings or request any external connection. It does not provide a whole-machine OS network-isolation attestation. Missing dependencies are a blocker, not permission to download. Published output contains only synthetic fixture labels and structured grades.

This is a position-sensitive failure of **one tiny local model on two sentences**, not a held-out evaluation, estimate of a frontier model, proof of general comprehension or of deployed behavior. Next discriminating test: with a separately frozen corpus of ambiguous paraphrases and quantities, measure abstention and justified correctness independently, against blind baselines. No real orders, operators or executions are involved.
