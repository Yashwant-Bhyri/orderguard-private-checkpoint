# Offline PREP dependency contract (unfilled; not approved)

This is a source crosswalk and a checklist for one future, separately approved
PREP. It contains no host selection, installed-byte claims, entrypoint approval,
or command to execute. Approval status: **not approved**. Exact PREP entry:
**not nominated**. The [scope finding](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7625678093)
and the following references are not authorization.

## Three distinct surfaces

| Surface | Pinned source and what it establishes |
| --- | --- |
| Pure constructor | [`plan.py` imports](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/8e62e01a831e4d56c4c358a51773b4d0082a88f6/research/offline_operator_materializer/plan.py#L1-L11) and [`build_pair`](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/8e62e01a831e4d56c4c358a51773b4d0082a88f6/research/offline_operator_materializer/plan.py#L382) consume injected sealed roles, census and observed SQLite/source facts; they return two v3 plan byte strings. The constructor does not create or inspect physical fixtures, import MCP, launch a child, or establish the truth of supplied facts. |
| Historical physical setup | [`fixture.py`](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/p4_continuous_delivery_independent/fixture.py#L84-L160) creates synthetic paths/rollback-journal databases and binds archive, pointer, notice and job state; it also calls stock preparation and publication helpers. Its [eager native/server import](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/p4_continuous_delivery_independent/fixture.py#L2-L13) [imports MCP](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/memory_native_tool/server.py#L10-L15) even when only doing an in-process read. |
| Historical child dispatch, not a nomination | [Context helper](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/memory_required_context_journey/runner.py#L60-L64) delegates publication to the [operator helper](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/memory_operator_journey/runner.py#L55-L79), which selects a sandbox profile, Python, and the stock CLI. The operator and [race helper](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/memory_publication_race/runner.py#L10-L19) import the MCP client. The [stock CLI](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/memory_operator/cli.py#L1-L14) imports the native server, but its [MCP service branch](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/memory_operator/cli.py#L214-L221) is not part of PREP. Importing a dependency grants no permission to run a service. |

[`reference.json`](reference.json) (SHA-256
`b3bd43f07b182e7465ccf9d888ce307e0961087056787a48064b088800892e87`)
is an AST work list of the `5343b8db` **RUN** roots. It is not PREP's
transitive graph, installed distribution census, import resolution record,
or launch allowlist. A package version, stdlib classifier, historical hash or
successful import is not an identity of the bytes selected for this run.

## Required rows in a future sealed PREP manifest

All rows below are **UNFILLED**. Do not give a blank row a permissive default.
Bind physical identities, not just path spellings. Keep execution dependencies
immutable; explicitly designate separately scoped writable outputs and record
their observed final identities and bytes. Identify reviewed source and deployed
bytes separately.

| Required row | Future separately enrolled values |
| --- | --- |
| Nomination and approvals | P4 nominates one dedicated PREP-only entry: commit/tree and entry blob, exact bounded operation, approved host/architecture, accountable actor and distinct reviewer, approved read/scratch/output roots, scope and attempt budget. Bind exact executable, bootstrap, command/argv, cwd, environment, profile/policy, and any required physical ownership/mount identities. Keep PREP independently approved from RUN. |
| Bootstrap and Python runtime | A verify-only bootstrap with byte pins cannot import project or third-party code to authenticate itself. Enroll exact interpreter executable and ABI/build, base stdlib and extension module bytes, dynamic loader and reachable linked runtime/native libraries. Bind `sqlite3`, `_sqlite3`, and the selected SQLite library (or sealed containing executable/shared image); record SQLite build/compile options and required rollback-journal **DELETE** behavior. The [stock read-only path](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/memory_native_tool/server.py#L123-L139) requires `mode=ro`, `query_only`, DELETE and no WAL/SHM; `[["delete"]]` is an actual scoped query result, not a configurable claim. |
| Installed dependency and origin closure | For the nominated graph, approve the exact installed MCP SDK files and every required transitive distribution and native dependency, if the stock path remains. Bind independently authenticated source artifact/provenance and digest, installed-tree per-file and aggregate digests (including metadata and loadable bytes), and the exact module/extension/namespace origin and loader per stage/child. Derive the graph on the nominated source and fail on unknown dynamic edges; do not infer approved installed bytes from wheel/version strings, installed metadata alone, or package listings. If the new entry removes a helper/MCP edge, prove its absence on that exact PREP graph instead of carrying RUN's packages forward. No fetch, install, resolver fallback, or service startup in PREP. |
| Search roots and import policy | Fix the ordered interpreter and import roots per stage: sealed stdlib/native origins, authenticated source tree, and only the explicitly enrolled dependency tree. Bind cwd and class of loader/finder and reject ambiguous shadow modules even if one would win lookup. Block implicit cwd or user/global site, ambient `PYTHONPATH`, executable `.pth` or customization hooks, mutable import overlays/caches, dynamic path edits and unapproved loader fallbacks. Distinguish origin-free builtins from selected files. Snapshot/compare before any protected import; pin execution to the same sealed object so the verifier cannot approve one path then load another. |
| Static child and asset allowlists | State the complete list, including explicit empty sets. If required, bind sandbox executable and exact policy and only named one-shot stock Memory **prepare/publish** operations under fixed argv/env/cwd/mounts and an expected terminal state. No arbitrary CLI dispatch. Enumerate each admitted read-only source/data input, manifest/layout/enrollment, SQLite writer/archive/inbox/jobs, locks, pointer, declared temporary/rollback-journal files, independently sealed observations/expected wire bytes and output destinations. State role, exact relative path, access mode and digest or narrowly typed expected creation under the approved root. A pickup/reader enrollment or expected frame as data is not permission to run its consumer. |
| Distinct approval and observation | Authenticate one immutable approved manifest independently of the candidate and runtime. Preserve a separate immutable observation of the actual bytes, origins, search order, imports, command, asset identities and effects from the matching stage. Compare exact selections to the closed approval before dependency use, protected writes, or starting an unapproved child; lock selections against substitution. Neither a same-version observation, a child-supplied digest, nor a successful PREP promotes an unapproved selection or authorizes RUN. |

**Blocking next dependency:** P4 must nominate the smallest source-pinned
physical PREP-only entry and its verify-only bootstrap, then have the exact
static graph and allowlists reviewed. Only then can authorized host owners
produce dependency/ownership evidence and ask for the separate PREP approval.
Do not use the composed RUN wrapper, OpenCode, stock MCP service start,
pickup/System One execution, recipient process, providers, or browser as
PREP dependencies or substitutes. A blank, ambiguous, mismatched or
unavailable row stops before protected writes or child dispatch; no fallback
to the historical composed fixture.
