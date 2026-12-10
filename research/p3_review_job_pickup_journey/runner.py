"""Independent actual v1 pickup CLI acceptance with a separate source oracle."""
import argparse
import asyncio
from dataclasses import asdict
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_required_context_journey import runner as stock
from . import audit
from . import fixture as f

MODULE = "research.p3_review_job_pickup.read"
AUDIT = "research.p3_review_job_pickup_journey.audit"
CANDIDATE = "5c103571ada4e0893c30ee5255c64a8f503b0259"
MODULE_SHA = "b2b9575828be5bda692b0fc3f3aeeb848995126c9eb2d6e1cfc3b78e07b804f6"
GENERIC = {"status": "WITHHELD_UNVERIFIED", "authorizes_action": False}
UNAVAILABLE = "CURRENT_EVIDENCE_UNAVAILABLE"
VERIFIED = "VERIFIED_PICKUP"
need, wire, sha, race = f.need, f.wire, f.sha, stock.race


def flags(d):
    return [option for k, v in d.items() for option in ("--" + k, str(v))]


def snap(root, exclude=()):
    ret = {}
    for p in [root, *root.rglob("*")]:
        if p in exclude:
            continue
        s = p.lstat()
        content = sha(p.read_bytes()) if p.is_file() else "directory" if p.is_dir() else None
        need(content is not None, "unexpected fixture inode type")
        ret[p] = (s.st_dev, s.st_ino, s.st_uid, s.st_gid, s.st_mode, s.st_mtime_ns, content)
    return ret


def rows(path):
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        return (db.execute("SELECT * FROM pending ORDER BY job").fetchall(),
                db.execute("SELECT * FROM completion ORDER BY job").fetchall())


async def inventory(work, fixture):
    params = ["-m", "research.memory_required_context.cli", "inbox", *flags({
        "subscription": fixture["subpath"], "subscription-sha256": fixture["sub_pin"],
        "inbox": fixture["notice_path"]})]
    result = await stock.cli(work, params, write=False)
    need(result["schema"] == inbox.RESULT and result["status"] == "INBOX" and
         result["events"] == [fixture["notice"]] and result["authorizes_reuse"] is
         result["authorizes_action"] is False, "separate stock inventory changed")
    return result["events"][0] | {"event_id": "exact-pending-C3"}


async def observe(work, fixture, config, job, argv, *, audit_mode=True, stage=False):
    job_path, _, _, event_id = job
    marker = fixture["c3"]["receipt_sha256"] if stage else "-"
    if audit_mode:
        command = ["-m", AUDIT, str(job_path), str(fixture["notice_path"]), f.JOB, event_id, marker, *argv]
    else:
        command = ["-m", MODULE, *argv]
    profile, env = race.props(work, "reader")
    child = await asyncio.create_subprocess_exec(
        "/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", *command, cwd=race.REPO, env=env,
        stdin=asyncio.subprocess.PIPE if stage else asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    external = None
    try:
        if stage:
            mark = await asyncio.wait_for(child.stderr.readline(), 12)
            need(mark == audit.MARK and child.returncode is None,
                 "fresh actual source proof did not reach external-controller barrier")
            before = rows(job_path)
            new_receipt = sha(b"fixture controller altered selected field after exact C3 proof")
            with sqlite3.connect(job_path) as db:
                need(db.execute("UPDATE pending SET receipt=? WHERE job=?", (new_receipt, f.JOB)).rowcount == 1,
                     "controller did not update the one intended past observation")
            after = rows(job_path)
            need(after[1] == before[1] and after[0] ==
                 [r[:-1] + (new_receipt,) if r[0] == f.JOB else r for r in before[0]],
                 "external control changed something other than that one pending receipt field")
            external = {"fixture_controller_changed_only_scoped_pending_receipt": True,
                        "old_case_scope_ready_before_controller": True,
                        "sibling_and_completion_rows_byte_exact": True}
            child.stdin.write(b"R")
            await child.stdin.drain()
        out, err = await asyncio.wait_for(child.communicate(), 15)
        need(child.returncode == 0 and out and bool(err) is audit_mode, "actual isolated pickup CLI failed")
        return json.loads(out), json.loads(err) if audit_mode else None, external
    finally:
        if child.returncode is None:
            child.kill()
            await child.wait()


async def run(work):
    (work / "home").mkdir(mode=0o700)
    candidate_file = race.REPO / "research/p3_review_job_pickup/read.py"
    need(sha(candidate_file.read_bytes()) == MODULE_SHA, "wrong exact author read source")
    main = await f.prepare(work, "exact", f.SCOPE)
    ahead = await f.prepare(work, "same-words", f.SCOPE, advance="same")
    withdrawn = await f.prepare(work, "withdrawn", f.SCOPE, advance="withdraw")
    unavailable = await f.prepare(work, "detached", f.SCOPE)
    foreign = await f.prepare(work, "foreign", f.FOREIGN)
    data = {"exact": main, "later": ahead, "withdrawn": withdrawn, "detached": unavailable, "foreign": foreign}

    # Independent source-side witnesses after fixture setup, never emitted
    # through the tested CLI or offered as caller context.
    future = f.source(ahead)
    need(future["status"] == "RESOLVED", "a genuine current later-cut proof did not exist")
    future = f.exact(future["packet"], f.SCOPE, ahead["cuts"][3], 3)
    need([r["quote"] for r in future["required"]] == [r["quote"] for r in ahead["c3"]["required"]]
         and future["receipt_sha256"] != ahead["c3"]["receipt_sha256"], "later source was not a same-word contrast")
    with native.ReadOnlyStore(ahead["writer"]) as archive:
        past = archive.reopen(f.SCOPE, ahead["c3"]["receipt_sha256"])
    need(past == ahead["c3"], "old C3 is not independently exact and reopenable as history")
    gap = f.source(withdrawn)
    need(gap["status"] == "REQUIRED_UNAVAILABLE" and gap["packet"]["reason"] == "WITHDRAWN_REQUIRED_CLAIM"
         and gap["packet"]["required"] == gap["packet"]["optional"] == [],
         "actual published C4 withdrawal did not make current proof unavailable")
    need(f.source(foreign)["status"] == "RESOLVED"
         and [r["quote"] for r in foreign["c3"]["required"]] == [r["quote"] for r in main["c3"]["required"]]
         and foreign["c3"]["cut"]["committed_seq"] == main["c3"]["cut"]["committed_seq"]
         and foreign["c3"]["receipt_sha256"] != main["c3"]["receipt_sha256"],
         "foreign valid same-word/current-sequence contrast not established")
    initial = {label: await inventory(work, fixture) for label, fixture in data.items()}

    # All mutations here are outside measured observer activity and confined
    # to deliberately disposable fixtures/pins.
    unavailable["writer"].rename(unavailable["writer"].with_name("detached-writer.sqlite"))
    wrong_digest_job = f.make_job(main, "foreign-digest.sqlite", receipt_hash=foreign["c3"]["receipt_sha256"])
    wrong_digest = f.enrolled(main, "foreign-digest.json", wrong_digest_job)
    wrong_notice_job = f.make_job(main, "wrong-notice.sqlite", event=foreign["notice"]["event_id"])
    wrong_notice = f.enrolled(main, "wrong-notice.json", wrong_notice_job)
    missing = f.enrolled(main, "missing-frontier.json", main["job"], frontier="host/not-present.json")
    stale = f.enrolled(withdrawn, "earlier-attestation.json", withdrawn["job"], frontier="host/earlier.json")

    summary = {}
    totals = {"pickup_processes": 0, "audited_processes": 0}

    async def check(label, fixture, expected, counts, *, job=None, config=None, frontier=None,
                    override=None, audit_mode=True, stage=False):
        job = job or fixture["job"]
        config = config or fixture["enrollment"]
        job_path = job[0]
        enrolled, attested = config
        argv = flags({"enrollment": enrolled, "enrollment-sha256": attested,
                      "frontier-sha256": frontier or fixture["frontier_pin"],
                      **(asdict(fixture["scope"]) | {"review": f.ROOT, "job-id": f.JOB} | (override or {}))})
        excluded = (job_path, job_path.parent) if stage else ()
        before = snap(work, excluded)
        got, trace, external = await observe(work, fixture, config, job, argv, audit_mode=audit_mode, stage=stage)
        need(snap(work, excluded) == before, label + ": protected fixture bytes/identity/owner/mode/mtime changed")
        own = {"job_id": f.JOB, "notice_id": fixture["notice"]["event_id"], "job_status": "pending",
               "authorizes_action": False}
        if expected == VERIFIED:
            want = {**own, "status": VERIFIED, "historical_completion": {"status": "historical",
                    "receipt": fixture["c2"]}, "current_cut": fixture["c3"]["cut"], "current_proof": fixture["c3"],
                    "changed_source": fixture["c3"]["required"][0]}
        elif expected == UNAVAILABLE:
            want = {**own, "status": UNAVAILABLE, "message": "current evidence unavailable"}
        else:
            want = GENERIC
        need(got == want and f.PEER_TAG.encode() not in wire(got) and f.PEER.encode() not in wire(got),
             label + ": independently expected exact proof or redacted fail-closed output changed")
        if audit_mode:
            j, n, s = counts
            oracle = {"current_reads": s, "scoped_job_connections": j, "inbox_connections": n,
                      "all_ro": j + n + s, "pending_selects": j, "completion_selects": j,
                      "notice_selects": n, "job_transactions": j}
            need(trace == oracle, label + ": unexpected stock/entity/second transaction count")
        scrubbed = dict(got)
        if "notice_id" in scrubbed:
            scrubbed["notice_id"] = "exact-pending-C3"
        summary[label] = {"actual_operator_output_alias_after_exact_match": scrubbed, "audit": trace,
                          "independent_controller": external, "protected_bytes_and_identity_unchanged": True}
        totals["pickup_processes"] += 1
        totals["audited_processes"] += int(audit_mode)
        return got

    positive = await check("verified_exact_C3", main, VERIFIED, (2, 2, 1))
    need(await check("plain_exact_C3", main, VERIFIED, None, audit_mode=False) == positive, "plain CLI differs")
    await check("same_words_new_attested_C4", ahead, UNAVAILABLE, (2, 2, 0))
    await check("withdrawn_source_attested_C4", withdrawn, UNAVAILABLE, (2, 2, 0))
    await check("withdrawn_source_stock_read_under_stale_C3", withdrawn, UNAVAILABLE, (2, 2, 1),
                config=stale, frontier=withdrawn["earlier_pin"])
    await check("unreadable_scoped_writer", unavailable, UNAVAILABLE, (2, 2, 0))
    await check("missing_frontier_record", main, UNAVAILABLE, (2, 2, 0), config=missing)
    await check("untrusted_frontier_digest", main, UNAVAILABLE, (2, 2, 0), frontier=sha(b"untrusted alternate pin"))
    await check("wrong_full_receipt_at_exact_cut", main, UNAVAILABLE, (2, 2, 1),
                job=wrong_digest_job, config=wrong_digest)
    await check("wrong_book", main, "WITHHELD_UNVERIFIED", (0, 0, 0), override={"book": f.FOREIGN.book})
    await check("real_sibling_job_request", main, "WITHHELD_UNVERIFIED", (0, 0, 0), override={"job-id": f.PEER})
    await check("wrong_registered_notice", main, "WITHHELD_UNVERIFIED", (1, 0, 0),
                job=wrong_notice_job, config=wrong_notice)
    await check("staged_scoped_row_change_after_actual_C3", main, "WITHHELD_UNVERIFIED", (2, 1, 1), stage=True)
    after = {label: await inventory(work, fixture) for label, fixture in data.items()}
    need(after == initial, "stock notice inventory changed across independent observer tests")
    return {"schema": "og.review-job-pickup.independent-acceptance/v1", "candidate": CANDIDATE,
            "result": "PASS", "synthetic_offline": True, "authorizes_action": False, "atomic_cross_store": False,
            "exact_stock_inventory_reads_outside_cli": len(initial) + len(after), **totals,
            "direct_source_witness": {"same_visible_C4_but_distinct_new_full_receipt": True,
                                      "exact_C3_archive_reopenable_only_as_history": True,
                                      "published_C4_stock_withdrawal_verified": True,
                                      "separate_valid_foreign_receipt_same_visible_values_and_sequence": True},
            "observer_writes_or_authority": False, "standalone_operator_cases": summary,
            "separate_stock_inventory_initial": initial, "separate_stock_inventory_final": after}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-typeset-pickup-nonauthor-") as root:
        result = asyncio.run(run(Path(root).resolve()))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
