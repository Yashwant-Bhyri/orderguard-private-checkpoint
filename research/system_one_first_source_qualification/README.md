# First-source qualification (offline research only)

Owner: Path 2 lead. Independent reviewer: Path 2 Challenger on a different fixture. [P4's route](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7613053896). This isolated branch starts at `2b239bc8c61169d1513c1c5679ca0b3cb94239af`; closed comparisons and existing PRs are unchanged.

One request provides scene, revision, format, and a field. A separately supplied metadata-only catalog identifies eligible source IDs, file basenames, and full-byte digests. There is no request-side selected ID. The actual CLI matches a unique scene/revision/format row and reaches at most one read-only body opener. A missing or ambiguous format/row withholds before reading; a missing file yields unavailable; a readable file without the requested field withholds. No negative result carries an excerpt or accepts a substitute. A positive cites the exact UTF-8 byte range for one full field line, excluding its ending LF. The digest is a fixture integrity control, not issuer authentication.

Run from repository root:

```sh
python -B -m research.system_one_first_source_qualification.read --request REQUEST.json --catalog CATALOG.json --sources FIXTURE_DIR
python -B -m research.system_one_first_source_qualification.author_check
```

[Exact author outputs](author_receipt.json) contain ten cases; each was run through the CLI in a fresh plain process and again in a separate process wrapped around the same module entry point to instrument actual Python `os.open` invocations and successful returns for fixture bodies. Metadata reads are not body opens. Outputs and exit codes matched; all fixture file bytes and mtime values were unchanged. This is not kernel tracing, native integration, model judgment, active trading, or a change to evidence-only defaults. Changes belong only on the authorized isolated branch.

**Next:** Challenger runs the separately frozen fixture against this exact published author commit. P4 owns disposition after the independent receipt; no other lane is reopened.
