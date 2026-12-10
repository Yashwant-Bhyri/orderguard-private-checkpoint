# 181-day archive fixture (frozen proposal, not an execution result)

Use a separate pinned catalog for each book with through_cut=181. Use each
revision as a distinct source: the entire UTF-8 text is the span, or point
at an explicitly missing source for null text. Do not manufacture evidence
for that null. Never enroll both books into a single scope. The public-safe
fictional corpus has no financial activity or model-generated labels.

expected.json is hand-derived truth separate from the projector: rows
are [book, key, effective, known, reader_status, expected proof revisions].
Historical queries at effective day 30 should show sources admitted
at the requested knowledge day, not claim they reached any past model.
On restart with the identical immutable enrollment, rerun all rows in
reverse order; expect exactly the same proof keys, revision, source bytes,
ranges, and statuses, with identical source image digests and no sidecars.
A mismatched pin must fail, not substitute a different cut or scope.
R3's missing dependency prevents even its available quote from being shown
as a complete closure; the historical r1/r2 cases still resolve.

Next: build an adapter against the pinned evidence catalog and compare the
actual stdio output with the manifest. This validates targeted time,
coverage and restart invariants only, not workload, production, semantic
correctness, historical delivery, tenancy enforcement, or live readiness.
