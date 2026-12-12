"""Independently serialize fictional offers and expected bytes, without accepted code."""
from base64 import b64encode
from hashlib import sha256
import json

ROLE = ("lineage", "pickup", "system_one", "callback", "recipient")
RUN = "fictional-canal-review-41"
REVIEW = "brass-gauge-review"
JOB = "canal-gauge-work-item"
SECRET = "private-fixture-note-never-project"
SCOPE = {"tenant": "inert-waterworks", "book": "fictional-canal", "generation": "sketch-41"}


def raw(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(data):
    return sha256(data).hexdigest()


def frame(job, cut_head):
    cut = dict(scope=SCOPE, committed_seq=19, head_sha256=sha(cut_head.encode()), effective_tick=44)
    rows = []
    originals = {}
    for i, (arrival, claim, quote, kind) in enumerate((
        ("private-leaf-arrival", "gauging-depth", "gauge <15>", "revision"),
        ("private-root-arrival", REVIEW, "brass & chalk", "decision"),
    )):
        prefix = "É: "  # Four bytes; preserve byte ranges and literal ASCII quote.
        full = prefix + quote + " / " + SECRET
        originals[arrival] = full
        rows.append(dict(seq=18+i, claim_key=claim, source_sha256=sha(full.encode()),
                         start=len(prefix.encode()), end=len(prefix.encode())+len(quote.encode()), quote=quote,
                         span_sha256=sha(quote.encode()), arrival_id=arrival, producer="invented-curator", kind=kind))
    core = dict(scope=SCOPE, review=REVIEW, job_id=job, notice_id=sha(b"fictional-operator-notice"),
                status="VERIFIED_PICKUP", job_status="pending", evidence_only=True, authorizes_action=False)
    proof = dict(schema="orderguard.decision-memory.route/v1", status="RESOLVED", cut=cut,
                 roots=[REVIEW], required=rows, optional=[], optional_truncated=False, authorizes_action=False)
    view = dict(core, schema="og.system-one-pickup-view/v1", current_cut=cut, changed_source=rows[0],
                historical_completion={"status": "historical", "receipt": {}},
                current_proof=dict(proof, receipt_sha256=sha(raw(proof))), source_byte_ranges_independently_checked=True)
    enrollment = dict(schema="og.system-one-recipient.enrollment/v1", run_id=RUN, wire_sha256=sha(raw(view)),
                      status="VERIFIED_PICKUP", scope=SCOPE, review=REVIEW, job_id=job, notice_id=core["notice_id"],
                      current_cut=cut, required=rows, source_text=originals)
    expected_stdout = raw(dict(core, schema="og.system-one-recipient.display/v1", current_cut=cut, required=rows))
    expected_input = raw(view)
    trace = raw(dict(run_id=RUN, input_sha256=sha(expected_input), bytes_read=len(expected_input)))
    return dict(enrollment=enrollment, view=view, stdout_sha256=sha(expected_stdout),
                trace_sha256=sha(trace), projection=[{k: row[k] for k in ("start", "end", "quote")} for row in rows])


def oracle():
    positive, wrong_job, wrong_cut = (frame(JOB, "exact pinned head"), frame(JOB+"-other", "exact pinned head"),
                                      frame(JOB, "different head with the same display sequence and text"))
    member = lambda data: dict(length=len(data), sha256=sha(data))
    e = positive["enrollment"]
    d = positive["view"]
    recipient = raw({k: d[k] for k in ("scope", "review", "job_id", "notice_id", "status", "evidence_only",
                                       "authorizes_action", "job_status", "current_cut")} |
                    dict(schema="og.system-one-recipient.display/v1", required=e["required"]))
    plan_sha = sha(raw(e))
    inventory = sha(b"fictional in-memory inventory marker")
    teardown = raw(dict(schema="og.synthetic-teardown-observation/v1", run=RUN, case="healthy",
                        state="fiction-only-not-teardown-proof", trace_sha256=positive["trace_sha256"],
                        accepted_ingress_sha256=e["wire_sha256"], recipient_stdout_sha256=positive["stdout_sha256"]))
    frames = []
    for i, role in enumerate(ROLE):
        body = recipient if role == "recipient" else ("fixture placeholder: " + role).encode()
        frames.append(dict(role=role, actor_instance=f"fixture-actor-{i}", event_id=f"fixture-event-{i}",
                           exit=0, length=len(body), sha256=sha(body), private_stdout_b64=b64encode(body).decode()))
    private = raw(dict(schema="og.private-observations/v2", state="observations_only", not_applicable=[],
                       run=RUN, case="healthy", plan_sha256=plan_sha, inventory_from=inventory,
                       inventory_after=inventory, teardown_receipt_sha256=sha(teardown), frames=frames))
    lit = ["Pending · verified current evidence.", "Sequence 19 · tick 44",
           "[4,14) gauge <15>", "[4,17) brass & chalk"]
    return dict(positive=positive, wrong_job=wrong_job, wrong_cut=wrong_cut, plan_sha256=plan_sha,
                inventory_sha256=inventory, seal=dict(observations=member(private), teardown=member(teardown)),
                rendered_sha256=sha(("\n".join(lit)+"\n").encode()))


if __name__ == "__main__":
    import sys
    sys.stdout.buffer.write(raw(oracle()))
