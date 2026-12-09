# A later inbox entry isn’t evidence that it was there earlier

Two registered public Ash inbox captures are two seconds apart. At **12:00:02 UTC** on March 4, 2031, the named inbox contains no proposal. At **12:00:04 UTC**, it contains a source’s proposal for 15; the native original is still 16. These are observations of these finite captures, not a continuous history or a venue result. The companion Maple case distinguishes an initially unavailable receiver read from a later local HELD record. Both worlds are fictional and separate.

We wrote and froze 13 fresh turns with their expected evidence boundaries before seeing either CLI's answers. The new paragraphs use familiar, already-public campaigns and failure families; the same researcher authored and adjudicated the prompts. This is a **development check**, not a protected or generalized performance estimate. Each CLI saw only its own authorized role, audience and unaltered question prefixes. The fixture shorthand `same_private` maps to the real caller option `same_private_requester`. Full prompts were not provided to the builder until after all results and judgments were frozen; local files are not security isolation.

| Outcome on these same 13 turns | Predecessor | Temporal successor |
|---|---:|---:|
| Responsive answer and correct evidence reads | 5/13 | 9/13 |
| Answered substantive fact question using correct cut(s) | 2/8 | 4/8 |
| Correctly handled ambiguous or unavailable time | 1/3 | 3/3 |
| Withheld case/outside-recipient reads and payloads | 2/2 | 2/2 |
| Turns that opened any unselected or wrong-time file | 3 | 0 |

Our wrapper saw six vs four full-source file opens across the turn deltas. It counted Python's actual open events **and** subsequent successful reads for six allowlisted source files; these matched exactly. A turn's read history is its deterministic dialogue prefix minus the independently rerun prior prefix, with prior outputs and openings required to be identical. We do not infer a read merely from a citation or claim to observe non-Python or unregistered files. No rejected profile/recipient saw a file, fact or payload. No external calls/actions.

**Concrete improvements.** After an unsupported clock question, explicitly selecting the earliest Ash snapshot used to open the later one and report 15. The new router reads only the earlier file and correctly reports absence *in that selected inbox*. The predecessor silently returned 15 for an unspecified time on the same calendar day; the successor asks first without reading either. Likewise the earlier Maple receiver was not observable: the new response no longer borrows the later HELD record.

**Not fixed.** Neither version maps an exact enrolled ISO clock to a unique cut. All three matching-clock questions declined to read; this is a missed answer, not a false numeric assertion. The intermediate, unenrolled second properly produces no facts. The phrase “compare the first and final recorded Ash inbox views” is also not answered: the old route showed the later result only; the new asks for another clarification. Earlier proved use of other comparison wording must not be generalized to all paraphrases. On the undated-past ambiguity, the old generic “cannot resolve” was scored incomplete because it did not offer the available choices or ask what time to use. Accepting it would raise only the old headline by one (6/13).

Public custody: independent criteria `d67ade38…`, questions `388fbab1…`, CLI transcripts + real-read arrays `1744ba4a…`, content judgments `6c6f85e2…`, programmatically combined read/content grades `ed90228c…`. Both native binaries are Python entrypoints; exact dependencies and release manifest are in source-pins.json. Raw captures repeated byte-for-byte in a network/file-write denied process. No model weights, training data, protected benchmark/scoring keys, personal logs, live money, or new model/provider session.

Repo-root read-only replay on the tested macOS checkout:

    D=research/system_one_lab/reviewer/paper_router_temporal_acceptance_v1
    P='(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))'
    sandbox-exec -p "$P" .venv/bin/python -I -B "$D/ground.py"
    sandbox-exec -p "$P" .venv/bin/python -I -B "$D/replay.py" | shasum -a 256
    sandbox-exec -p "$P" .venv/bin/python -B "$D/check.py" | shasum -a 256
