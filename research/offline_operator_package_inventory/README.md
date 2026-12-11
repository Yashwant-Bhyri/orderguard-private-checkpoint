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

## Reproduce the checked-in reference

Run from the repository root with **final CPython 3.12.12**. This is the only
interpreter qualified for this inventory increment; check the concrete
`python3.12` command rather than relying on the system's default Python.

    python3.12 --version
    python3.12 -ISB research/offline_operator_package_inventory/test_provenance.py -v
    python3.12 -ISB research/offline_operator_package_inventory/scan.py \
      --base 5343b8db846a94c6bd4e025f0bb214b2d214f816 | \
      cmp - research/offline_operator_package_inventory/reference.json

Known reference SHA-256: `b3bd43f07b182e7465ccf9d888ce307e0961087056787a48064b088800892e87`.
The `og.static-python-source-inventory/v2` report records the interpreter
implementation/version and the exact names used for static standard-library
classification, from a single capture of `sys.stdlib_module_names`. Its
`module_names_sha256` covers the sorted ASCII JSON array using compact
separators and no final newline. The known 3.12.12 reference has 301 names
and classification SHA-256
`793da5d88f4fc0657dd068d12b07b32dc501833ac45e7eeaee8fab4443a84f35`.
The CLI reports an unsupported interpreter or missing/invalid classification
input on stderr with exit 2, before reading Git data. A different build
reporting the same version may produce a different classification set;
compare the actual report bytes. This record does not authenticate an
interpreter binary or prove that a classified module can be imported.

Dynamic commands, arbitrary path selection, namespace/extension loaders and
external dependencies may escape this heuristic. Some conservative edges
may not execute. Do not convert this inventory, repository source parity or a
verification report into a launch allowlist without independent complete
dependency enrollment, immutable snapshot-to-import pinning, exact host
ownership and separate approval.
