# Verify-only bootstrap

Install bootstrap.py and the exact separately reviewed verify.py as sibling
regular files in an independently controlled **physical directory outside the
candidate**. The project owner and host operator must authenticate the bootstrap,
the Python interpreter and standard library deployment, and the external
manifest digest. Do not copy this bootstrap out of an offered candidate and
treat that as an authenticated installation.

Run the approved interpreter with:

    python3 -I -S -B /trusted/checks/bootstrap.py --root /candidate --manifest /trusted/sealed.json --manifest-sha256 <external-pin>

The bootstrap requires isolation flags, looks up an external no-follow
pathname, reads a bounded verifier snapshot, checks the compiled-in source
digest of the exact reviewed verifier, and runs only those bytes. It never adds
the candidate to the import path or executes a candidate file. An unapproved
verifier is refused without loading it. A symlinked or malformed entry name
does not produce a successful check. Self-checking does not authenticate the
Python interpreter or this bootstrap: those are prior external trust inputs.

The output is a **verification report only**. A clean exit does not attest
host authorization, verify actual runtime dependencies/import resolution,
guarantee that the tree remains unchanged after the scan, or start a launcher.
Production import requires a protected immutable snapshot and a separately
reviewed import/runtime boundary. No fallback / launch mode is available here.
