# Fixed synthetic operator output boundary

Run from this exact private-workflow revision, supplying a separate checkout
or export of public walkthrough commit `3890106f61e7e45499d14c20dd804927c7ed4daa`:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m research.offline_operator_release_boundary /path/to/exact/public-export
```

Python and Node are required on the ordinary local development environment.
This is not setup or authorization for either gated run. The program copies
only pinned source bytes into two separate disposable input directories; it
does not run arbitrary paths from the supplied checkout. It then invokes the
already reviewed private synthetic handoff and public synthetic walkthrough
once each, in separate local child processes. A fixed private result remains
internal. The only successful stdout is the byte-matched public walkthrough;
that public child must itself finish successfully. Missing or modified source,
over-limit output, stderr, expiry, a nonzero exit, or mismatched output yields
one neutral line and no retry. The two child invocations share a four-second
budget; failing children are stopped. Source checks and trusted local Python/
Node executables are not host qualification, authentication, or a sandbox.

The two fixtures are independent and do **not** share an enrolled review,
attempt, source lineage, or evidence receipt. This only demonstrates a fixed
synthetic audience boundary, not private evidence authorizing a public result,
a generic process supervisor, production result release, stock execution,
approval, real custody, browser behavior, or PREP/RUN.

New tests only (including the independent public export for the actual CLI):

```sh
ORDERGUARD_PUBLIC_EXPORT=/path/to/exact/public-export PYTHONDONTWRITEBYTECODE=1 \
  python3 -m unittest -v research.offline_operator_release_boundary.test_entry
```
