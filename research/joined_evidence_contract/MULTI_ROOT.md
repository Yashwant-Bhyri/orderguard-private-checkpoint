# Two roots, one shared correction

Local research increment on #11, not a maintainer acceptance decision or change to the default MCP catalog. The writer, request, exact UTF-8 locations, and declared revision closure are fixture-enrolled. A valid joint packet does not authenticate a source, cover undeclared dependencies, or establish a model's use of the evidence.

Use two separate checkouts: this fixture branch and the clean Path 1 runtime at `4a12292014385e37aa3d8d4552a2d82685e38f8e`. With the existing Python MCP dependency on macOS:

    python -B research/joined_evidence_contract/multi_root_fixture.py --memory-repo /local/pinned/path1

The runner checks the Path 1 pin and source cleanliness, runs under sandbox-exec network denial, uses only temporary synthetic data, and invokes separate stock MCP and Path 2 evidence-only processes. It emits structured assertions, not native or owner records.

| Cut / observation | A | B | Same-scope independent sibling |
| --- | --- | --- | --- |
| 5, original published | Resolved with shared d1 | Resolved with identical d1 span | Resolved |
| 7, committed but unpublished | Whole read unavailable | Whole read unavailable | Whole read unavailable: publication lag is writer-wide |
| 7, A corrected and published | Resolved with d2 | Contradicted: declared d1 superseded; no spans | Exact original span |
| 8, B updated and published | Resolved with d2 | Resolved with identical d2 span | Exact original span |
| 8, d2 body absent from published export | Unavailable, no partial spans | Unavailable, no partial spans | Exact original span |

The absence control keeps the exact committed writer and catalog but builds a separate closed export without the required body. The real reader reports `MISSING_EVIDENCE`; it is distinct from `SUPERSEDED` and not a general currentness or write-durability claim. Before and after the correction, each root reports the shared occurrence at the same byte locator as its peer; the complete source bytes and a deliberately repeated literal prevent treating an equal excerpt as the same occurrence. A rehashed A packet sent to the independently enrolled B request at the same cut is refused without consumer output. Conservative nonresponse at a stale publication is separate from the unaffected sibling once a valid current export is available.
