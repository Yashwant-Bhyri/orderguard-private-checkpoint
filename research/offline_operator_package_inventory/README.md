# Static Python source inventory, not launch authorization

`scan.py` reads Python source from an exact Git tree and parses it as an AST.
It does not import a package member, run an entry point, open a fixture, call a
provider, or execute a subprocess named in the source. The only child it uses
is Git to read pinned blobs. The output is a candidate work list: traced
relative/absolute local imports, existing package initializers, likely module
literals, unresolved/non-stdlib names, asset literals, and dispatch/path edits
that require independent resolution. A known bare probe import is mapped to
its source path but its runtime search-path edit remains an outstanding
boundary. Search-path and invocation evidence for stdlib, actual third-party
versions, executables, assets and the JavaScript graph are not supplied.

Run from the repository:

    python3 -B research/offline_operator_package_inventory/test_scan.py -v
    python3 -B research/offline_operator_package_inventory/scan.py --base <full-commit-pin>

Dynamic commands, arbitrary path selection, namespace/extension loaders and
external dependencies may escape this heuristic. Some conservative edges
may not execute. Do not convert this inventory, repository source parity or a
verification report into a launch allowlist without independent complete
dependency enrollment, immutable snapshot-to-import pinning, exact host
ownership and separate approval.
