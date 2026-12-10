# A packet budget is not a consumer-message budget

This **offline research reader** exercises the actual long-coverage compiler in a subprocess. It checks the returned packet against a pinned reference, places its exact canonical text beside a synthetic multilingual host note, and serializes a complete, fixed two-part example message. It measures the final UTF-8 bytes, including escaping the inner JSON, before writing any payload to stdout. A separate test process reads stdout, extracts the embedded evidence and verifies its bytes against the source. No models, tools, network calls, production hooks or authentication are involved.

On the 145-day fictional case, the new upstream compiler and downstream adapter independently enforce different capacities:

| Upstream cap (canonical packet bytes) | Packet | Complete example message | Observed boundary |
|---:|---|---:|---|
| 4,126 | None | None | Even an ample consumer budget produces no payload. |
| 4,127 | Required only | 4,607 bytes | At 4,606, exit 4 and zero stdout. |
| 4,601 | Required plus optional | 5,121 bytes | At 5,120, exit 4 and zero stdout. |

The required-only message has 4,599 Unicode characters, **not** 4,599 bytes. The default diagnostic CLI's pretty-printed stdout is 5,592 bytes for that case; that too is a different representation. Neither the experimental wrapper nor these numbers establish model context capacity, token cost, or receipt at a model. Blob/hash equality is checked locally, not authenticated origin. The adapter intentionally does not repack or discard evidence to force a rejected message through. Zero stdout on a capacity block is not an atomic-write guarantee for an interrupted transport.

Use Python 3.11+ in this folder:

```sh
python3 -B -m unittest -v test_handoff
python3 -B handoff.py --case case-027 --max-packet-bytes 4127 --max-declared-wire-bytes 4607
```

The second command writes the complete example message without a trailing newline; check the exit status. Exit 3: upstream reference unavailable/unverified (including upstream capacity rejection). Exit 4: this particular consumer representation does not fit. This is a diagnostic tool, not an upstream schema change or proof that any existing agent connector uses this serialization.
