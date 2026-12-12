# Test-only synthetic same-job operator display and private readback

Exact base `303c6d346e949f54702cb693fddfd047d909a709`. The fixed public and
private entrypoints at that pin use different subjects. This separate test
does not alter those entrypoints and does not use either as a claim of identity.

The fixture oracle was generated before the glue by `freeze.py`, without
importing the recipient, projector, or private parser. Its checked-in raw
SHA-256 is `f9073276fd49f0aea4d0fe9322dd9acbdf78276d5c2d2c65f5b74e64271c6913`.
It freezes the canonical raw input and enrollment for each donor, expected
observed recipient stdout and separate trace digests, and exact private pair
member lengths and digests. This is an independent fixture calculation, not
an independently authored review.

For each arm, run **one** unchanged standalone recipient on disposable bytes.
Require the real exit, exact stdout, exact accepted-ingress bytes, and actual
dedicated trace naming the run and hashing that ingress. The verified raw
recipient output is checked against the pre-frozen target **scope, run, job,
review, notice and full cut**, then captured as the actual recipient frame
in the exact private pair. Its linked companion records the actual trace,
ingress and output digests; it is not proof of teardown. Other private
receipt roles are explicitly fictional placeholders. The existing
`DisposableSlot` and `PairedReviewerHandoff` reopen the pre-enrolled exact
pair once through a fixture reviewer capability. Only after that succeeds is
the same recipient's narrowly allowlisted literal card passed through the
unchanged Node `browser_intake.mjs` in a fake container. Nothing from the
private pair, handoff, precise scope/IDs, full proof or archive is printed.

| Arm | Recipient receipt | Private reopen | Public intake |
| --- | --- | ---: | ---: |
| Exact same run/job/review/full cut | Exact accepted | 1 | 1 |
| Wrong job, identical visible text | Authentically accepted as donor in fixture | 0 | 0 |
| Wrong head, same job/sequence/tick/text | Authentically accepted as donor in fixture | 0 | 0 |
| Lost private readback | Exact accepted | 1 | 0 |

Donors run in separate disposable fixture processes; they reuse labels only
to isolate the changed field. Only the exact arm emits the literal display
with exit 0. All others return the same screened neutral line and exit 2.
There is no automatic retry; private readback loss is a failed synthetic
attempt, not success or reason to retry. Counts are per fresh arm.

From the repository root, with Python 3.12 and Node available:

```sh
python3 -I -B research/offline_operator_same_job_fixture/freeze.py | cmp - research/offline_operator_same_job_fixture/frozen.json
python3 -B -m unittest -v research.offline_operator_same_job_fixture.test_journey
python3 -B -m research.offline_operator_same_job_fixture positive
```

No OpenCode, browser, real operator/host/identity, stock/launcher chain,
production defaults or PREP/RUN executes. This does not attest real custody,
native acceptance, clean teardown, physical display, provider delivery,
review approval, authorization or readiness to launch.
