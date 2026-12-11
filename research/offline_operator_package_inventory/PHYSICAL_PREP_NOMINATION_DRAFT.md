# Physical PREP nomination draft (not executable or approved)

Source base: `d656a3c2b8f82f3ae3f580cbd5a9dd78b03878e7`.
Scope and evidence: the [v3 decision packet](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/9d0f275b1661c37db7725d2d49c5b25ca7499d59/research/offline_operator_wire/COLD_START_DECISION.md),
[P1 operation receipt](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7632157027)
and [separate dependency contract](PREP_DEPENDENCIES.md). This document
proposes a closed interface, not a host nomination, command approval,
installed-byte claim, fixture, or permission to run.

## Entry decision

**No reviewed physical PREP entry or sufficient verify-only bootstrap pin
is available.** At this base:

- `prep_verify.py::verify_inert_prep` (blob
  `c1acfb9ac302704a84c906db8fdd1696581bb8f3`) accepts only the inert
  mock scheme and an injected observation callback, with an expressly
  empty dispatch list. It cannot observe a host or admit stock children.
- `research/offline_operator_package_tree/bootstrap.py` (blob
  `ae87e55bc5ee024271b60742cf7a3f996f5b612e`) is useful as a source
  pattern: it verifies the pinned tree through an external verifier
  without importing it. Its report neither pins the installed PREP
  dependency origins nor keeps the checked objects immutable through use.
  Do not relabel this as physical PREP admission.
- `research/offline_operator_pure_join/compose.py` (blob
  `905cc383cde39fd0d666a27046a2bd8b00bd14a1`) passes injected facts to
  byte construction. Both-or-neither returned bytes are not physical
  rollback, stock readback, or a custody seal. The historical composed
  entry starts delivery after fixture setup and is expressly excluded.

The proposed future interface below has deliberately **unbound** slots.
The braces are literal documentation notation, not shell interpolation
or runnable defaults:

    exact argv:
      {approved_absolute_python} -I -S -B {external_reviewed_verify_only_bootstrap}
      --mode prepare-v3 --manifest {read_only_approval_manifest}
      --manifest-sha256 {independently_supplied_manifest_pin}

The first stage verifies and returns an admission record; it cannot
invoke the producer or import candidate or third-party code. The accountable
owner separately feeds the record and the *same* frozen objects to a
reviewed PREP-only producer. Pin both entry objects (commit/tree/blob,
deployed file bytes, identity and owner) and both executable identities
and argv vectors; the proposed bootstrap argv does not supply missing
producer argv. Refuse independent second-stage start unless PREP approval
binds the producer, exact admission, and observations. Pin cwd to an
explicit sealed, non-writable package root. Environment is cleared and
replaced by an exact allowlist: explicitly pinned locale/encoding and
per-case private temporary root if needed; no ambient PATH, HOME,
PYTHONPATH, user/site packages, customization or network/provider
credentials. Use absolute child executables and declared arguments only.
Use an isolated non-admin synthetic account with denied network and no
accessible personal paths. Trusted verifier, independent approvals and
protected custody are outside package, fixture and child access.

## Closed operation schedule and receipts

Each numbered item is a named allowed operation, not a general-purpose
CLI selector.

1. Healthy and lag are disjoint frozen case scopes. In healthy, then in
   lag: one stock layout prepare, followed by the C1/2, C2/4 and C3/6
   publications, first publication admitted only from the enrolled
   starting state; each later one must name the exact previous pointer.
   This is 2 prepare + 6 publish stock children; bootstrap or independent
   observation is not part of this count. Every child receipt binds case,
   operation, original argv/config/input digest, pre/post writer and
   publication heads, and actual start/EOF/wait/exit or timeout and output
   identities, captured before helpers reduce results.
2. In-process scoped stock readback verifies C2 and C3 exact RESOLVED
   receipt bytes and C1 historical archive. Healthy ends with C3 writer
   and publication at sequence 6, tick 507 and exact required quote
   spans. In lag, append C4/8 locally without publication. Independently
   check C3 head at actual ancestor row 6, exact C4 head at row 8,
   identical C3 pointer bytes, retained C3 archive, pending exact C3
   notice/job, unchanged C2 completion and typed PUBLICATION_LAG with
   null proof. Observe in-process reads/appends as such, not as child exits.
3. Materialize bounded role inputs and expected wire digests as **data**.
   Freeze the separate schema-valid foreign control frame and its
   independently provided hash, keeping target enrollment unchanged;
   no third stock layout or foreign invocation. Sync each final stock
   case inventory and per-instance C3/C4/role/plan v3 seals via protected
   custody, separate from child output and future RUN scratch. Role
   inputs/hashes are expectations, not observed stage output.

No RUN wrapper, pickup/System One execution, stock MCP service startup,
OpenCode, recipient, browser, live accounts, providers, retry, or
fallback. The in-process stock import dependency is not permission to
start a service. On a missing/mismatched or ambiguously observed step,
stop with the last confirmed phase, uncertain phase and unattempted
phases; distinguish pre-write denial, partial effects and unknown
effects. Withhold both usable seals, retain protected evidence, and do
not automatically rerun, delete or claim rollback.

## Independent admission measurements and stop rules

The actual observation must be independent of the offered manifest and
of the candidate. Retain exact selected and measured identities privately;
publish only screened pin/verdict. Blank, unavailable, ambiguous, or
different fields deny before any protected write or stock child:

- Named arm64 host/VM and accountable host owner, non-admin identity,
  device/mount/ownership and access flags at approved package, each
  fixture and temp root, and protected custody location; exact isolation
  policy/executable bytes and network/file access boundary. Appointments
  for fixture custodian and non-author operator/reviewer are separate.
- Approved source commit/tree, entry and bootstrap blobs and authenticated
  deployment bytes. Exact interpreter bytes/ABI/build, stdlib tree and
  builtins, loader/linked-native bytes; exact sqlite3/_sqlite3/SQLite
  objects/compile options and scoped observed DELETE journal mode, mode=ro,
  query_only, and no WAL/SHM for readback. Inventory result must bind the
  same objects used; a point-in-time adjacent path/hash is insufficient.
- For a stock graph retaining MCP: authenticated artifact provenance and
  hashes for MCP and every actually selected transitive distribution and
  native object, exact immutable installed per-file and aggregate
  identities, installed metadata and loadable bytes, per-stage module
  name, finder/loader and selected origin in the exact ordered sealed
  roots. Report any dynamic edge and fail if unclassified; if this
  future entry removes MCP, review exact absent edge rather than assuming
  it. A package version, inventory of declared versions, or historical
  host digest is not selected installed-byte evidence.
- Closed read/write/create assets and operations with pinned type,
  identity, rights, and expected digests (or narrowly authorized
  creation), role and destination. Separately authenticate PREP scope,
  command/env/cwd, phase/child cap, allowed paths, and per-case oracle.
  Reject RUN artifacts as PREP operations, unexpected implicit import
  roots, shadowing, mutable overlays, and any missing receipt or seal.

A later **separate RUN** decision requires the final package and actual
approved per-case v3 seals, independent protected receipt/teardown
handoff, qualified isolated host, and exact one-attempt controls; this
draft cannot supply them. P1 timing remains outside this interface.

**Reviewable now:** non-author source review checks (a) no existing
bootstrap is falsely nominated, (b) the authority/observation and
bootstrap/producer boundaries are explicit, (c) two disjoint stock
layouts/eight named children, C4-only local lag and transport-only
foreign data accord with P1, and (d) each unbound field is explicitly a
pre-write/pre-child stop. No runtime proof is claimed. P4 owns the next
source-only entry and bootstrap nomination; P1 can review against the
operation oracle. Physical evidence can only follow approval and actual
independent custody.
