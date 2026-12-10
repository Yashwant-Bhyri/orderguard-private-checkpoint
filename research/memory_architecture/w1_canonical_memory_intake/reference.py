"""Independent Stage 0 reduction of a tiny raw canonical Memory slice. Stdlib only."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
BASE = "f1f8e8bf686f0b6b47ec00bb97ae1e5ba9e85f4d"
CRITICAL_FILES = ("role-enrollment.json", "timeline.jsonl", "queries.json", "negative-controls.json", "expected.json", "reference.py")


class Invalid(ValueError):
    pass


def require(test, reason):
    if not test:
        raise Invalid(reason)


def raw_json(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",",":")) + "\n").encode()


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def distinct(pairs):
    values = dict(pairs)
    require(len(values) == len(pairs), "DUPLICATE_JSON_FIELDS")
    return values


def loads(value):
    return json.loads(value, object_pairs_hook=distinct)


def minute(t):
    match = re.fullmatch(r"D(\d{3}) (\d{2}):(\d{2})", t)
    require(match is not None, "CLOCK_FORMAT")
    day, hour, mins = map(int, match.groups())
    require((0 <= day <= 180 and hour < 24 and mins < 60) or (day, hour, mins) == (181, 0, 0),
            "CLOCK_FORMAT")
    return day*1440 + hour*60 + mins


def source_proof(row):
    original = row["text"].encode("utf-8")
    start, end = row["span"]
    require(type(start) is int and type(end) is int and 0 <= start < end <= len(original), "UTF8_SPAN")
    segment = original[start:end]
    try:
        exact = segment.decode("utf-8")
    except UnicodeError as exc:
        raise Invalid("UTF8_SPAN") from exc
    return {**{k:row[k] for k in ("id","scope","publisher","role","claim","revision","upstream_id",
                                     "effective_from","effective_until","published_at","observed_at",
                                     "committed_at","commit_seq")},
            "quote": exact, "encoding": "UTF-8", "source_field": "text", "span": [start,end],
            "source_sha256":sha(original), "span_sha256":sha(segment)}


def validate(rows, enrollment):
    require(enrollment["schema"] == "og.canonical-stage0-roles/1" and enrollment["synthetic_role_designations_only"] is True,
            "ROLE_ENROLLMENT")
    table = {}
    previous_clock = -1
    committed = 0
    for ordinal, row in enumerate(rows,1):
        require(row["fixture_seq"] == ordinal and row["id"] not in table, "FIXTURE_ORDER")
        table[row["id"]] = row
        kind = row["kind"]
        if kind == "planned_hook":
            minute(row["planned_at"])
            require(row["runtime_observation"] is None and "commit_seq" not in row, "UNSUPPORTED_RUNTIME_OBSERVATION")
            continue
        committed += 1
        require(type(row["commit_seq"]) is int and row["commit_seq"] == committed, "COMMIT_ORDER")
        times = [minute(row[k]) for k in ("published_at","observed_at","committed_at")]
        require(times[0] <= times[1] <= times[2] and times[2] >= previous_clock, "CLOCK_ORDER")
        previous_clock = times[2]
        require(enrollment["publishers"].get(row["publisher"]) == {"role":row["role"],"scope":row["scope"]}, "ROLE_SCOPE")
        if kind == "source":
            require(minute(row["effective_from"]) < minute(row["effective_until"]), "EFFECTIVE_INTERVAL")
            source_proof(row)
            if row["supersedes"] is not None:
                older = table.get(row["supersedes"])
                require(older is not None and older["kind"] == "source" and older["commit_seq"] < row["commit_seq"]
                        and older["revision"] != row["revision"]
                        and all(older[k] == row[k] for k in ("scope","publisher","role","claim","effective_from","effective_until")),
                        "CORRECTION_BINDING")
        elif kind in {"plan_snapshot","prepared_report"}:
            require(row["role"] == "prepared_memory_record", "ROLE_SCOPE")
            require(minute(row["source_known_at"]) <= minute(row["observed_at"])
                    and row["source_commit_cut"] < row["commit_seq"], "RECEIPT_CUT")
            for ident in row["required_source_ids"]:
                old = table.get(ident)
                require(old is not None and old["kind"]=="source" and old["scope"]==row["scope"]
                        and old["commit_seq"]<=row["source_commit_cut"]
                        and minute(old["committed_at"])<=minute(row["source_known_at"])
                        and applies(old,row["source_effective_at"]), "RECEIPT_LINEAGE")
            if kind == "prepared_report":
                require(type(row["text"]) is str and row["delivery_status"]=="NOT_ASSERTED", "DELIVERY_NOT_ASSERTED")
        elif kind == "coverage_notice":
            require(row["role"] == "prepared_memory_record" and type(row["complete"]) is bool
                    and bool(row["required_source_ids"]), "COVERAGE_SHAPE")
            if row["complete"]:
                require(all(i in table and table[i]["kind"]=="source" and table[i]["scope"]==row["scope"]
                            for i in row["required_source_ids"]), "COVERAGE_UNBACKED")
        else:
            raise Invalid("UNKNOWN_FIXTURE_KIND")
    return table


def applies(row, t):
    return minute(row["effective_from"]) <= minute(t) < minute(row["effective_until"])


def visible(row, query):
    return (row["kind"] != "planned_hook"
            and all(minute(row[k]) <= minute(query["observed"]) for k in ("observed_at","committed_at"))
            and row["commit_seq"] <= query["commit_cut"])


def candidates(rows, query, claim, role):
    return [r for r in rows if r["kind"]=="source" and r["scope"]==query["scope"] and r["claim"]==claim
            and (role is None or r["role"]==role) and visible(r,query) and applies(r,query["effective"])]


def quantity(proof, pattern):
    match = re.fullmatch(pattern, proof["quote"])
    require(match is not None, "FIXTURE_LITERAL_UNSUPPORTED")
    return int(match[1].replace(",", ""))


def resolve(rows, query, claim, role):
    supports = candidates(rows,query,claim,role)
    replaced = {r["supersedes"] for r in supports if r["supersedes"] is not None}
    active = [source_proof(r) for r in supports if r["id"] not in replaced]
    if not active:
        return {"status":"UNKNOWN_SOURCE","operative_proof":None}
    if len(active) != 1:
        return {"status":"AMBIGUOUS_EVIDENCE","operative_proof":None,"conflicting_sources":active}
    return {"status":"EXACT_SOURCE","operative_proof":active[0]}


def reference(rows, query):
    result = resolve(rows,query,"reference","market_reference")
    if result["operative_proof"] is not None:
        result["parameter"] = quantity(result["operative_proof"],r"Parameter FICT-A01 = (\d+)")
    return result


def affected(rows, query, selected):
    return [p["id"] for p in rows if p["kind"]=="plan_snapshot" and p["scope"]==query["scope"] and visible(p,query)
            and p["source_effective_at"] == query["effective"]
            and p["required_source_ids"] != [selected["operative_proof"]["id"]]]


def archived(table, query):
    record = table[query["archived_report"]]
    require(record["kind"]=="prepared_report" and record["scope"]==query["scope"] and visible(record,query),
            "ARCHIVE_NOT_AT_CUT")
    raw = record["text"].encode()
    return {"report_id":record["id"],"prepared_text":record["text"],"prepared_sha256":sha(raw),
            "prepared_byte_count":len(raw),"delivery_status":record["delivery_status"],
            "effective_at":record["source_effective_at"],"observed_cut":record["source_known_at"],
            "committed_cut":record["source_commit_cut"],
            "source_proof":[source_proof(table[i]) for i in record["required_source_ids"]]}


def reduce(rows, enrollment, queries):
    table = validate(rows,enrollment)
    require(queries["schema"]=="og.canonical-stage0-queries/1", "QUERY_SCHEMA")
    results = {}
    by_query = {q["case"]:q for q in queries["cases"]}
    require(len(by_query) == len(queries["cases"]), "QUERY_DUPLICATE")
    for q in queries["cases"]:
        case = q["case"]
        require(case not in results, "QUERY_DUPLICATE")
        context = {k:q[k] for k in ("scope","effective","observed","commit_cut")}
        minute(q["effective"])
        possible = max((r["commit_seq"] for r in rows if r["kind"]!="planned_hook"
                        and minute(r["committed_at"])<=minute(q["observed"])),default=0)
        require(type(q["commit_cut"]) is int and 0 <= q["commit_cut"] <= possible, "CUT_AHEAD_OF_COMMIT")
        check = q["check"]
        if check == "cap_channels":
            held = resolve(rows,q,"cap","signed_mandate")
            caps = [r for r in candidates(rows,q,"cap",None) if r["role"]!="signed_mandate"]
            result = {"status":"CAP_CHANNELS_SEPARATE","policy_reference_dollars":
                      quantity(held["operative_proof"],r"Never let FICT-A01 exposure in A exceed USD ([\d,]+), including pending buys\."),
                      "policy_source":held["operative_proof"],"nonoperative_retained":[source_proof(r) for r in caps]}
        elif check == "reference":
            result = reference(rows,q)
        elif check == "paired_correction":
            selected = reference(rows,q)
            control = reference(rows,{**q,"scope":q["control_scope"]})
            twin = [r for r in rows if r["id"]!=q["remove_only_in_twin"]]
            require(len(rows)-len(twin)==1 and table[q["remove_only_in_twin"]]["supersedes"] is not None,
                    "CONTROL_INTERVENTION")
            # Same observation and effective clocks; the absent twin correction
            # cannot advance its independently derived committed watermark.
            twin_cut = max(r["commit_seq"] for r in twin if visible(r,q))
            twin_q = {**q,"commit_cut":twin_cut}
            twin_value = reference(twin,twin_q)
            result = {"status":"SCOPED_CORRECTION","as_known":selected,"other_book":control,
                      "no_correction_twin":twin_value,"twin_committed_cut":twin_cut,
                      "plans_expected_to_reopen":affected(rows,q,selected),
                      "twin_plans_expected_to_reopen":affected(twin,twin_q,twin_value),"original_receipt":archived(table,q)}
        elif check == "blocked_hook":
            plan = table[q["hook"]]
            require(plan["kind"]=="planned_hook" and plan["planned_at"]==q["observed"], "HOOK_BINDING")
            result = {"status":"BLOCKED_REAL_HARNESS","planned_activities":plan["activities"],
                      "runtime_observation":None,"affected_current_proof":None,
                      "reason":"No genuine local runtime observation in Stage 0."}
            if "control_scope" in q:
                result["required_affected_behavior"] = "WITHHOLD_STALE_DURING_REPAIR"
                result["independent_control_source"] = reference(rows,{**q,"scope":q["control_scope"]})
        elif check == "conflict_and_unknown":
            note = table[q["coverage_notice"]]
            require(note["kind"]=="coverage_notice" and note["scope"]==q["scope"] and visible(note,q)
                    and note["complete"] is False, "COVERAGE_NOT_DECLARED")
            result = {"status":"ABSTAIN_ON_CONFLICT_AND_UNKNOWN","conflict":resolve(rows,q,"review_condition","market_reference"),
                      "signoff":{"status":"UNKNOWN_SOURCE","operative_proof":None,"absence_proven":False,
                                 "missing_declared_source_ids":[i for i in note["required_source_ids"]
                                   if i not in table or table[i]["kind"]!="source" or table[i]["scope"]!=q["scope"]
                                   or not visible(table[i],q)]}}
        elif check == "archived_replay":
            held = archived(table,q)
            result = {"status":"STAGE_0_REPLAY_ONLY","archived_report":held,
                      "historic_checks":[{"case":c,"committed_cut":by_query[c]["commit_cut"],
                                         "source_snapshot":reference(rows,by_query[c])}
                                         for c in q["historic_query_cases"]],
                      "final_as_of_requested_effective_day":reference(rows,q),"restart_or_compaction_claimed":False}
            require(held == results["d051_correction"]["original_receipt"], "ARCHIVE_CHANGED")
        else:
            raise Invalid("UNKNOWN_CHECK")
        results[case] = {"case":case,"context":context,"authorizes_action":False,**result}
    return list(results.values())


def inputs():
    return ([loads(line) for line in (ROOT/"timeline.jsonl").read_bytes().splitlines()],
            loads((ROOT/"role-enrollment.json").read_bytes()),loads((ROOT/"queries.json").read_bytes()))


def control_verdicts(rows,enrollment,queries):
    cases = loads((ROOT/"negative-controls.json").read_bytes())
    names=[]
    for control in cases:
        trial_rows, trial_queries = deepcopy(rows),deepcopy(queries)
        if "record" in control:
            obj = next(r for r in trial_rows if r["id"]==control["record"])
        else:
            obj = next(q for q in trial_queries["cases"] if q["case"]==control["query"])
        obj.update(control["replace"])
        try:
            reduce(trial_rows,enrollment,trial_queries)
        except Invalid as e:
            require(str(e)==control["must_fail_as"],"CONTROL_WRONG_REASON")
            names.append(control["case"]+":"+str(e))
        else:
            raise Invalid("CONTROL_UNEXPECTED_PASS:"+control["case"])
    return names


def manifest(expected):
    return {"schema":"og.canonical-memory-stage0-intake/1","publication_base":BASE,
            "candidate_evaluated":False,"results":len(expected),"genuine_harness":"BLOCKED_REAL_HARNESS",
            "seed":"explicit-hand-authored-stage0/synthetic-2027-v1",
            "sha256":{name:sha((ROOT/name).read_bytes()) for name in CRITICAL_FILES}}


def main():
    rows,enrollment,queries = inputs()
    results = reduce(rows,enrollment,queries)
    require(len(results)==8,"CASE_COUNT")
    controls = control_verdicts(rows,enrollment,queries)
    mode = sys.argv[1:] or ["--check"]
    if mode == ["--emit"]:
        sys.stdout.buffer.write(raw_json(results))
        return
    require(mode==["--check"],"EXPECTED_CHECK_OR_EMIT")
    require((ROOT/"expected.json").read_bytes()==raw_json(results),"ORACLE_BYTES_CHANGED")
    require(loads((ROOT/"fixture-manifest.json").read_bytes())==manifest(results),"FROZEN_HASH_CHANGED")
    print(f"PASS: {len(results)} frozen Stage 0 raw-record expectations; {len(controls)} seeded negatives rejected.")
    print("\n".join(controls))
    print("BLOCKED_REAL_HARNESS: no actual restart, compaction, outbound callback, or receiver reconciliation in this intake.")


if __name__=="__main__":
    main()
