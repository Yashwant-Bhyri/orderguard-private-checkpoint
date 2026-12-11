# Standalone pre-import package-tree seal (inert proposal)

Author base `15dbad49a31a1818f0dd50270926aa598c106f3f`. Reserved
in [issue #1](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7623329901).
No launcher integration is part of this change. The gate checks an entire
on-disk candidate, not just named entry points or a self-declared digest in the
candidate. It never imports a candidate member, modifies it or invokes a
launcher.

## Controlled bootstrap contract

Before touching the candidate, an independently trusted bootstrap must hold
the exact verifier source and the manifest's **already authenticated** SHA-256
from the custodian, outside the directory being checked. An adjacent offered
hash, or recomputing a hash to approve offered manifest content, is not
authentication. The custodian's host-side preparation and the bootstrap
executable trust chain are separate unresolved decisions.

The proposed isolated command below is descriptive; it was **not run** against
a package or for this author verification. Use trusted Python and the
independently pinned verifier installed outside the tree, a trusted working
directory, and isolated stdlib flags. All three paths supplied by the bootstrap
must be physical absolute paths without symlink components.

```sh
TRUSTED_PYTHON -I -S -B /OUTSIDE/verify.py \
    --root /CHECKED/PACKAGE --manifest /OUTSIDE/manifest.json \
    --manifest-sha256 INDEPENDENT_MANIFEST_SHA256
```

The external file is checked for standalone regular shape and bounded size.
The supplied digest is compared against its entire bytes **before JSON
interpretation or candidate root open**. Its fixed schema is
`og.offline-operator.package-tree/v1`, with only `schema` and `entries` at top
level. JSON is canonical UTF-8 with sorted keys, compact separators and no
trailing LF, duplicate key or non-finite value. Entry paths are strictly
sorted, distinct ASCII names or slash-delimited relative components, with
`.` as the root. A casefold alias, missing manifest parent, dot components,
foreign absolute path, or unbounded content refuses the entire seal.

- Directory: `{"kind":"directory","mode":448,"path":"."}`. The mode is the
  exact integer permission bits (448 = `0700`); every directory, including
  empty directories and the root, must be enrolled.
- File: `{"kind":"file","mode":420,"path":"helper.py","sha256":"…","size":N}`.
  Use the exact complete file bytes for the size and lowercase SHA-256. No
  special bits, symlinks, hardlinked regular files, aliases, FIFOs or other
  special nodes are admitted.

Bounds: 3 MiB manifest, 8,192 entries, at most 32 relative path components,
32 MiB per regular file and 512 MiB total regular-file bytes. Traversal uses
no-follow opens relative to directory file descriptors, checks exact entries
and modes, rejects other devices and repeated physical identities, and rejects
extra or missing committed names. It checks name/stat agreement before and
after reading and reopens the root name at the end. The proposed CLI returns
counts only on success and a fixed generic refusal on verification failure.

## Inert author checks only

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
    python -I -S -B research/offline_operator_package_tree/test_inert.py -v
```

The unit checks call only the standalone verifier API on disposable invented
trees, including a sentinel Python file that would write a marker if imported.
They never invoke the proposed CLI, import the sentinel, run an application,
touch an approved fixture/launcher, or start a process under review.

This is a bounded local, point-in-time file-tree check. It does not enforce
immutability between checking and a future import, independent ownership,
ACL/xattr or mount policy, Python's interpreter/stdlib/shared-library integrity,
or containment against a collaborating same-identity process or host
administrator. Even a successful seal cannot authorize execution, prove
transport/teardown, or grant preparation, cold-start, native adoption or
custody approval. A separately authorized isolated launch and trusted copy/
import policy remain pending.
