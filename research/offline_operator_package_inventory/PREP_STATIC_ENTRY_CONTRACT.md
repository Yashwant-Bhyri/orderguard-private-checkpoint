# PREP entry boundaries: source nomination, not authority

Base `5845f8001261748e78eba073504a44ff5c4eae88`. This narrows the
[physical nomination draft](PHYSICAL_PREP_NOMINATION_DRAFT.md) after
[P1's review](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7632625462).
The [accepted inert schedule checker](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7632874478)
and [operation oracle](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7632157027)
remain separate. Nothing here installs, imports, prepares, or invokes
a stock operation. Every braced slot is **unbound** and denies use.

## Named candidate: no-go

[Bootstrap `74be38b2`](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/74be38b27a880d9da99736fc2959a08771f15087/research/offline_operator_package_tree/bootstrap.py)
(blob `ae87e55bc5ee024271b60742cf7a3f996f5b612e`) checks a bounded,
separately pinned verifier snapshot and runs that verifier without adding
candidate imports. This is useful verify-only prior art, **not** either
nominated entry. Its current argv accepts only `--root`, `--manifest`,
and `--manifest-sha256`; it has no PREP mode. It does not authenticate
its interpreter/own bootstrap, bind dependency/loader selections, retain
immutable candidate identity through producer use, or return authority.
No aliasing, extra flag, existing wrapper, or report conversion can fill
those gaps. The old composed launcher and the inert PREP test are not
fallbacks.

## Separate, future argv vectors

These are ordered **literal argument vectors**, not shell snippets.
A future review must pin both complete vectors including absolute executable
and exact byte identities, explicit cwd, environment, isolation policy,
protected root identities, and bounded observations. The two Python pins
may agree if independently enrolled; neither inherits from the other.

| Role | Ordered argv fields, currently unbound |
| --- | --- |
| External verify-only entry | `[{V_PY}, "-I", "-S", "-B", {V_ENTRY}, "--frozen-root", {INPUT_ROOT}, "--approved-manifest", {V_POLICY_FILE}, "--approved-sha256", {V_POLICY_PIN}, "--closure-map", {V_CLOSURE_FILE}, "--closure-sha256", {V_CLOSURE_PIN}]` |
| Separately approved PREP-only producer | `[{P_PY}, "-I", "-S", "-B", {P_ENTRY}, "--admission-record", {V_RECORD}, "--admission-sha256", {V_RECORD_PIN}, "--prep-approval", {P_APPROVAL_FILE}, "--prep-approval-sha256", {P_APPROVAL_PIN}]` |

The first vector emits a bounded private measurement record; no spawn port,
candidate import, or producer/run switch exists. The operator—not the
verifier, manifest, or stdout consumer—could start the second vector only
after authenticating an independent PREP approval and confirming the same
frozen objects. The approval pins the actual verifier record, producer
identity/vector and exact effect scope; none of those is inferred from its
neighboring filename, a successful exit, or a self-produced digest. The
producer has no generic command selector. Paths and per-operation limits
come from the exact approved record, never ambient argument defaults.

## Proposed non-invoking measurement boundary

- `measure(enrolledSelections, readFrozenObjects) -> Measured | Denied`.
  The bounded input is an exact schema, independently authenticated
  expected-manifest/closure pins, ordered stage/child selection lists, and
  frozen read-only object references. The read-only interface exposes only
  enrolled object identity/metadata, bounded bytes and bounded ordered
  member enumeration; no import, arbitrary path lookup, spawn, write,
  credentials or network. Pin cardinality, byte, traversal and time
  bounds in the future exact policy; missing limits deny. Measure all
  entries, then compare to the expectations, not the reverse. An
  unreadable/ambiguous member cannot become an absent dependency.
- The private result binds the approved manifest and both argv-plan
  digests, independently supplied host/scope/policy identity, a fresh
  admission identity, and the measured frozen identities: interpreter,
  bootstrap/checker, runtime and per-stage selected ordered roots,
  executable/loader/module origins, case-independent read-only inputs,
  and exact intended writable roles. Include any scope/lifetime
  discontinuity as refusal, not as a partial authorization. Protect
  the authenticated record outside candidate and producer write access;
  receipt consumers may publish only screened evidence.
- **Same measured objects through use:** approved names are locators, not
  identity. A future owner must retain verified read-only object references
  or an independently sealed snapshot with protected stable mount/root
  binding. The producer and named children can read only that retained
  object set, with no broader writable/search overlay. Bind executable,
  source and data selections to the same objects before first use and
  named child dispatch. A reopened mutable pathname, matching new digest,
  or mere held descriptor without immutable custody is insufficient.
  Lost custody or origin continuity withholds, not remeasures against an
  unreviewed replacement.

## Remaining exact rows and scope

- **External bootstrap:** reviewed verifier entry/checker source blobs and
  deployed bytes, authenticated verifier executable/ABI, base stdlib,
  builtins, loader and reachable native objects. The verifier is external,
  stdlib-only and cannot import the candidate or the candidate's dependency
  graph to validate it. `-I -S -B` is necessary here, not a proof of actual
  selected roots or host isolation.
- **Producer and eight named effect children:** new PREP-only source tree
  and import entry, exact absolute selected executable/argv/policy and
  asset map per stage/child, no dynamic dispatch. Enroll Python,
  `sqlite3`/`_sqlite3`/selected SQLite and required readback settings.
  If the narrowed stock module graph still imports MCP, independently
  seal the exact installed transitive distributions, metadata and loadable
  files/origins even without service startup; if not, review its exact
  absent edge. A RUN dependency list or a version string cannot substitute.
  Logical builtin origins, loader identities, linked-native selections,
  and unknown dynamic edges need explicit treatment before use.
- **Narrow physical roles:** verified immutable package/runtime/input
  roots; only independently authorized disjoint healthy and lag fixture
  output roots and explicitly assigned per-case PREP temporary roots;
  foreign frame is read-only data, not a fixture tree or dispatch.
  Protected verifier evidence and final fixture/plan/seal custody are
  separate and outside child-writable roots. No RUN scratch, ambient temp,
  cwd-based imports, PATH lookup, HOME, PYTHONPATH, site packages,
  customization, mutable caches or shared personal directories. Exact
  paths, owner, host, observation and custody pins remain unfilled.
- **Forbidden transitively:** measured launcher witness, old v1 launch
  or spool route, composed RUN wrapper, pickup/System One runtime, MCP
  service, OpenCode, recipient/browser, provider, fallback and retry.
  No imports or launch rights are inherited from those routes.

**Decision:** P4 owns nomination of the missing exact source and closure;
P1 can independently review them against the prepared operation oracle.
No physical effects before the approved PREFLIGHT object set and the
separate named host/scope PREP decision; result/seal eligibility follows
the independently observed case receipts, not the measurement itself.
RUN is a separate future decision. This document supplies neither entry
implementation nor an installed-byte, mount, custody, or permission claim.
