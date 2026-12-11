# Offline smoke receipt comparison (synthetic only)

This standalone, read-only check consumes an **already saved** receipt for
[the #21 smoke rehearsal](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/pull/21).
It never starts the rehearsal or any child, opens a browser, or changes the
source or producer. It does not verify native or stock activity, physical
teardown, operational freshness, or permission to launch, repeat, or promote.

From a repository checkout with Python 3 (stdlib only, POSIX regular files):

```sh
python3 -B research/offline_operator_receipt_check/check.py RECEIPT
python3 -B research/offline_operator_receipt_check/check.py RECEIPT \
  --observation OBSERVATION \
  --expected-observation-sha256 TRUSTED_HEX \
  --expected-invocation EXPECTED_ID
```

Stdout is one fixed JSON line terminating with LF. No source text, path, or
observation details are emitted.

| Exit | Verdict | Meaning |
| --- | --- | --- |
| 3 | `matches_fixture` | Exact 3,169 raw stdout bytes (including final LF) matched the reviewed synthetic fixture; no observation arguments were supplied. A pasted exact copy earns only this result. |
| 0 | `matches_pinned_observation` | Those exact bytes also match the separately pinned observation for the expected invocation and exact #21 subject. |
| 2 | `unverified` | Invalid or incomplete inputs, observation, or byte match. A supplied partial or invalid observation never falls back to fixture-only. |

The expected observation SHA-256 must come from a separate trusted reviewer
or custodian route. The expected invocation ID must come from the reviewing
workflow's independent selection. Neither should be taken from the submitted
artifact or populated from untrusted metadata. The observer should hold the
original stdout and record what they actually observed. The CLI cannot
establish who produced the pin, prevent self-supplied flags, determine
freshness, or revoke a prior observation. Repeating a check against the same
correctly pinned historical record can match again; it does not attest a new run.

The observation is a bounded (4,096 bytes) ASCII JSON object: sorted keys,
compact separators (`,` and `:`), and one final LF. Exactly these fields are
required; duplicate/extra keys, altered types, and ambiguous process outcomes
are refused.

| Fields | Expected values |
| --- | --- |
| `schema` | `og.synthetic-offline-replay-observation/v1` |
| `subject_commit`, `subject_tree` | Published #21 commit `f43accc914234b6280fecd27df790223f042be91` and tree `9788f263b695d517a0c92de5143655ced68ffb52` |
| `command` | `["node","research/offline_operator_same_book/rehearse.mjs"]` |
| `invocation_id`, `observer_id` | Independently selected invocation and reporter label, each 8–64 letters/digits/underscores/hyphens, starting alphanumeric; labels are not credentials |
| `observed_utc` | Actual observation time in `YYYY-MM-DDTHH:MM:SSZ` format; not a freshness assertion |
| `node`, `python` | Objects with only `sha256` (lowercase executable identity hash) and `version` (numeric three-part version, optional leading `v`) |
| `exit_code`, `signal`, `stderr_bytes` | Integer `0`, JSON `null`, integer `0` respectively |
| `stdout_bytes`, `stdout_sha256` | Integer `3169` and `3af78d6abf51e638e5ef48b565ca56e7e658b02d058619906e0bd99bb76acc12` |

The earlier non-author #21 replay ran a local commit with the same tree
and parent, not the published subject commit required above. Its saved raw
stdout can be compared as golden bytes; no corresponding matching published
observation is asserted or enrolled by this change. Author tests generate fresh
fictional records and never run the old rehearsal:

```sh
python3 -B -m unittest -v research.offline_operator_receipt_check.test_check
```
