# Read-only evidence handoff: Memory to System One

This is a research fixture for the maintainer handoff, not an enabled product adapter. It sends actual Path 1 Memory MCP evidence to a separate Path 2 research consumer over stdin. No real owner history or native paper action, inference, or default MCP change is involved.

1. Keep an isolated checkout of the published Path 1 commit `80679d7093396f7fce59cd3620a67a65b6cbbb63` from draft #2. Do not cherry-pick the Path 1 runtime into the Path 2 branch just to run the check.
2. On a Mac with the existing project Python 3.11+ and installed MCP dependency, run from this candidate tree:

       python -B research/joined_evidence_contract/run_handoff.py --memory-repo /path/to/pinned/path-1-checkout

   The runner verifies the producer pin and relevant source cleanliness, launches under macOS network denial, creates disposable data, and retains no checkout state. It does not use a hosted model or download dependencies.
3. Expect one joined case with two declared source occurrences, observed at original and corrected cuts around a genuine committed-but-unpublished Memory lag. Where a required occurrence cannot be read, expose no partial evidence. Independently frozen request coordinates distinguish each knowledge cut from the same effective point. Check original UTF-8 bytes and source IDs against the fixture, not just display text or matching paragraph content.
4. Test a trusted transport pin over fresh candidate bytes against separately trusted expected scope, cut and full declared closure. A well-formed earlier-cut packet, same-scope narrower packet, or a packet missing an enrolled dependency does not satisfy the request, even when serialized and hashed again. Ownership/signature authenticity and undeclared semantic completeness are not claims of this fixture.

The local consumer always remains evidence-only; judgment, owner authentication/attribution, freshness beyond the witnessed cut, and trading authority are outside this protocol. Knowledge-cut integers here are Memory sequence numbers, not native receiver event heads. The declared dependency graph and the independent source enrollment are separate from both transport integrity and permission to act.
