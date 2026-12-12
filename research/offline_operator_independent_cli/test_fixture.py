"""Standalone author test oracle; does not import/read either candidate parser."""
from base64 import b64encode
from hashlib import sha256
import json

A = "og.synthetic-independent-target/v1"
B = "og.synthetic-independent-offer/v1"
RESULT = ("Pending · verified current evidence.\nSequence 27 · tick 208\n"
          "[3,16) north <valve>\n[3,17) ceramic & tape\n").encode()


def raw(o):
    return json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def digest(b):
    return sha256(b).hexdigest()


def records(*, run="fixture-tower-xviii", review="review-balance-lever", tick=208):
    ids = dict(scope=dict(tenant="inert-ceramics", book="dummy-station", generation="fixture-g5"),
               review=review, job_id="work-item-balance", notice_id=digest(b"test-only notice"))
    cut = dict(scope=ids["scope"], committed_seq=27, head_sha256=digest(b"test-only cut"), effective_tick=tick)
    originals = {}
    rows = []
    for seq, arrival, quote, claim, mode in (
        (26, "invented-source-a", "north <valve>", "weather-view", "source"),
        (27, "invented-source-b", "ceramic & tape", review, "decision"),
    ):
        full = "β:" + quote + "; never publish this private fixture suffix"
        originals[arrival] = full
        rows.append(dict(seq=seq, claim_key=claim, start=3, end=3+len(quote), quote=quote,
                         source_sha256=digest(full.encode()), span_sha256=digest(quote.encode()),
                         arrival_id=arrival, producer="fixture-staff", kind=mode))
    proof = dict(schema="orderguard.decision-memory.route/v1", status="RESOLVED", cut=cut, roots=[review],
                 required=rows, optional=[], optional_truncated=False, authorizes_action=False)
    assessed = dict(**ids, status="VERIFIED_PICKUP", evidence_only=True, authorizes_action=False, job_status="pending")
    source = dict(**assessed, schema="og.system-one-pickup-view/v1", current_cut=cut,
                  current_proof=dict(proof, receipt_sha256=digest(raw(proof))), changed_source=rows[0],
                  source_byte_ranges_independently_checked=True, historical_completion={"status":"historical","receipt":{}})
    enrollment = dict(**ids, schema="og.system-one-recipient.enrollment/v1", wire_sha256=digest(raw(source)),
                      run_id=run, status="VERIFIED_PICKUP", current_cut=cut, required=rows, source_text=originals)
    display = raw(dict(**assessed, schema="og.system-one-recipient.display/v1", current_cut=cut, required=rows))
    trace = raw(dict(run_id=run, input_sha256=enrollment["wire_sha256"], bytes_read=len(raw(source))))
    return dict(enrollment=enrollment, view=source, stdout_sha256=digest(display), trace_sha256=digest(trace)), display


def plan():
    case, display = records()
    target = {k:v for k,v in case.items() if k != "view"}
    enrollment = target["enrollment"]
    run = enrollment["run_id"]
    inventory = digest(b"irrelevant synthetic closed inventory")
    end = raw(dict(schema="og.synthetic-teardown-observation/v1", run=run, case="healthy",
                   state="fiction-only-not-teardown-proof", trace_sha256=target["trace_sha256"],
                   accepted_ingress_sha256=enrollment["wire_sha256"], recipient_stdout_sha256=target["stdout_sha256"]))
    captures = []
    for i, role in enumerate(("lineage", "pickup", "system_one", "callback", "recipient")):
        stdout = display if role == "recipient" else ("fixture placeholder: "+role).encode()
        captures.append(dict(role=role, actor_instance=f"fixture-actor-{i}", event_id=f"fixture-event-{i}", exit=0,
                             length=len(stdout), sha256=digest(stdout), private_stdout_b64=b64encode(stdout).decode()))
    pair = raw(dict(schema="og.private-observations/v2", state="observations_only", not_applicable=[],
                    run=run, case="healthy", plan_sha256=digest(raw(enrollment)), inventory_from=inventory,
                    inventory_after=inventory, teardown_receipt_sha256=digest(end), frames=captures))
    member = lambda data: dict(length=len(data), sha256=digest(data))
    return dict(schema=A, target=target, inventory_sha256=inventory,
                seal=dict(observations=member(pair), teardown=member(end)), rendered_sha256=digest(RESULT))


def offer(**changes):
    return dict(schema=B, offer=records(**changes)[0])
