# Actual offline OpenCode callback → unchanged portable recipient

This isolated experiment starts at **prebound synthetic System One output**, not a live pickup or producer. The new tool is a local one-use stdio MCP exposing only those exact UTF-8 bytes. It has no query, receiver, job, alternate book, or source-history API. The real installed OpenCode 1.18.18 CLI invokes it. A file-local deterministic model-interface double, not an LLM, observes the native callback's tool-role result and forwards exactly one fresh matching result to the independently pinned portable recipient. No source or fixture is used as a prompt instruction.

| Synthetic arm | Native tool outcome | Portable recipient and visible result |
|---|---|---|
| Complete | 3,145-byte enrolled no-LF view | Same bytes at actual recipient; pending job shows **12 pads** and **mark trial pads** |
| Explicit unavailable | 402-byte enrolled no-LF view | Same bytes at actual recipient; shows pending/current unavailable; no current value, cut, or fallback |
| Missing result | Tool returns a 16-byte no-view marker | No recipient process, generic refusal |
| Different actual call ID | Correct bytes, wrong fresh ID | No recipient process, generic refusal |
| Retained-only restart | Old native call still visible; no new call | No recipient process, generic refusal |
| Ambiguous | MCP supplies *two* complete bodies; this OpenCode build joins them with a blank line | No recipient process, generic refusal |

These are separate boundaries. (1) The unchanged native DB records completed tool, arguments, call ID and actual tool result. (2) The provider-interface callback inspects that runtime's tool-role, tool name, call ID, exact UTF-8 body length and digest, before parsing, without reserialization. A transport pin alone does not decide which job may be shown: independently pinned recipient enrollment still governs. (3) The unchanged recipient reads actual stdin in a separate child. Its own private trace and accepted-ingress pipe are drained concurrently; the latter must match the handed-off bytes verbatim on acceptance. (4) Its same-invocation exit, canonical stdout and **native CLI's actual emitted text** are compared. Negative arms with no child are transport refusals, **not** claims a recipient received an unavailable view. If a correctly pinned frame carries a different job from the separately enrolled job, the actual recipient returns a generic exit-2 refusal. The underlying portable CLI is untouched.

## Reproduce

Requires existing macOS OpenCode at `/opt/homebrew/bin/opencode`, exact binary SHA-256 `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`; compatible Python with the already installed MCP package; and unchanged recipient `research/system_one_recipient_stdio/recipient.py` SHA-256 `2abde600900ab9a57b6f93f1f5468a15826257d1851d2ff7008368de9eb753f7`. No downloads or credentials. From the root of the candidate checkout:

    python -B research/system_one_recipient_opencode/author_run.py > /tmp/og-stub-check.json
    diff -u research/system_one_recipient_opencode/author_observed.json /tmp/og-stub-check.json

An external reviewer can use different synthetic content, job/scope/cuts, full originals, run ID and independent pins without importing any author fixture:

    python -B research/system_one_recipient_opencode/run.py --frame VIEW --frame-sha256 TRANSPORT_SHA --enrollment FILE --enrollment-sha256 ENROLL_SHA --run-id TOKEN --mode deliver

Modes: deliver, missing, wrong-call, retained, ambiguous. VIEW is exactly one canonical no-LF synthetic stdout view; FILE is the independent [portable enrollment](../system_one_recipient_stdio/). Supply complete fixture originals and expected wire digest independently *before* any process starts. Do not derive authorization pins from the view being offered. The single-arm result on stdout includes ephemeral actual native IDs, child PID, ingress length/digest, visible display and control results. Do not store private views; author_observed.json is a stable synthetic aggregate. A successful harness exit for a control means observed generic refusal, not acceptance. If the host is not pinned, or an expected effect is absent, the runner errors; no hosted fallback.

The native process tree runs under kernel network denial (real EPERM control) and cannot write outside the disposable runtime directory. The immutable fixture copies are outside that writable directory; the host starts with synthetic HOME/XDG state, the named local provider and tool only, no default plugins or model fetching. The outer test controller creates its temporary fixture; this is not sandboxing against arbitrary reads of the whole host. Nothing installs or changes a default, and no closed upstream suite runs. This demonstrates exact isolated offline runtime transport, **not** native production adoption, identity/custody, a live end-to-end producer, a real model's judgment, approval or any job/order action.
