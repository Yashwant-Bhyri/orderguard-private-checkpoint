# Explicit per-case scratch boundary (source and inert checks only)

The dedicated single-review launcher requires the trusted parent (outside the
v3 plan, separately from received data) to pass `--scratch-base`, `--scratch-dev`
and `--scratch-ino`. Supply the approved physical absolute path and the
independently recorded `st_dev` / `st_ino` of that same existing directory.
Never discover these from an offered plan, assume a same-named replacement is
authorized, or substitute ambient temporary storage.

Before the sealed-inventory callback, any stock witness or child, reject a
relative or symlink-aliased location, incorrect device/inode, non-directory,
wrong owner, mode other than `0700`, nonempty initial case directory, or
ambient/default location. The path and ancestry must be disjoint from the
protected fixture root (which contains all enrolled fixture roles), the
sealed-plan file and the package checkout. Exact physical identities are
checked in both directions against those roles as well as canonical paths.
No default allocation or allocation-probe write is needed. The launcher's
private spool directory and both native transport temporary directories receive
the **same approved directory** through the explicit `dir` argument. The path's
identity/private-mode check runs again before the launcher allocation and
at the transport-call boundary. Any rejected binding is a launch failure,
not an evidence result; public card/receipt schema is unchanged.

The active launcher pins and calls the dedicated `scoped_run.py` sibling,
never the legacy transport. This deliberately duplicates the accepted transport
function body except for its explicit required scratch parameter/allocator;
the original source, two-arm harness callers, pins and prior receipts remain
unchanged. The sibling shares the frozen helper definitions, and the inert
AST check compares all process and receipt code other than the allocation
context. Do not sync future changes between the copies without renewing the
source review and the single-review source pin.

Only the new inert checks ran:

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  python -B -m unittest -v research.offline_operator_wire.test_scratch_scope
```

These are check-then-use controls on a cooperating local filesystem, not
race-free descriptor-relative allocation, a guarantee about mounts, ACLs or
host administrators, or enforcement against an untrusted process running as
the same identity. External roles not yet represented in the launcher
(including independent reviewer custody) require separately authorized path
separation and handoff proof. Inert stubs do not establish real containment,
execution, teardown, cold-start behavior or approval of any host, operator,
case path or command. The workload and independent approval gates remain
unexecuted.
