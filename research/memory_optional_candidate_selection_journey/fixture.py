"""Independently specified synthetic reconstruction records for the window swap."""
from dataclasses import asdict
import random

from ..memory_publication_race import runner as race

CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
GOLD = "og.memory-optional-context.gold/v1"
LINKS = "og.memory-optional-candidate-selection.links/v1"
TICK, CAP, ITEM_CAP, BYTE_CAP = 72, 8, 4, 250
SCOPES = {"east": asdict(race.MAIN), "west": asdict(race.PEER)}
RECENT_EAST = ["reconstruction-cursor", "active-handoff-plan", "fresh-digest-proof", "near-retry-drill",
               "epoch-word-repeat", "fresh-owner-signal", "index-workbench", "old-bridge-check"]
RECENT_WEST = ["west-current-thread", "west-copy-of-witness", "west-fixture-layout"]
OLDER = {
    "rebuild": ["past-journal-witness", "carbon-seal"],
    "handover": ["prior-custody-review"],
    "unlinked": [],
    "west-audit": [],
}
RELEVANT = {
    "rebuild": ["fresh-digest-proof", "old-bridge-check", "past-journal-witness", "carbon-seal"],
    "handover": ["fresh-owner-signal", "prior-custody-review", "archived-side-exception"],
    "unlinked": ["fresh-digest-proof"],
    "west-audit": ["west-current-thread"],
}
CHECKS = {
    "fresh-digest-proof": "CHECK_FRESH_APPEND_DIGEST",
    "old-bridge-check": "CHECK_NEW_READER_COMPATIBILITY",
    "past-journal-witness": "CHECK_WITNESSED_JOURNAL_EPOCH",
    "carbon-seal": "COMPARE_ORIGINAL_SERIAL_BEFORE_REPEATING",
    "fresh-owner-signal": "ESCALATE_TO_CURRENT_CUSTODIAN",
    "prior-custody-review": "READ_PRECEDENT_BEFORE_HANDING_OFF",
    "archived-side-exception": "INSPECT_SECOND_HOP_CUSTODY_EXCEPTION",
    "west-current-thread": "CHECK_WEST_LOCAL_CHECKPOINT",
}
WITNESS = "A witnessed checkpoint proves the sealed journal did not advance on restart. Compare independent ledger evidence and witness before reopening."


def record(ident, at, topic, summary, *, book="east", channel="artifact", expires=None):
    return {"id": ident, "scope": SCOPES[book], "channel": channel, "topic": topic, "summary": summary,
            "source_ref": f"fixture://journal/{ident}", "available_from": at, "expires_at": expires}


def corpus(shuffle=True):
    items = [
        record("reconstruction-cursor", 70, "checkpoint audit task",
               "Current scoped task: reconstruct the index after the fixture reset."),
        record("active-handoff-plan", 69, "custody handoff task",
               "Current scoped task: identify a safe owner after the fixture route changed."),
        record("fresh-digest-proof", 68, "fresh journal checkpoint digest",
               "The current journal witness tied its latest restart to a changed append digest; verify the fresh digest separately."),
        record("near-retry-drill", 67, "restart recovery journal checkpoint",
               "A toy recovery tally echoes the sealed journal witness and ledger vocabulary, but measures a different rehearsal."),
        record("epoch-word-repeat", 66, "recovery restart checkpoint evidence",
               "An index page repeats journal witness ledger terms and provides no reconstruction finding."),
        record("fresh-owner-signal", 65, "fresh custody owner evidence",
               "A new handoff check found the named custodian effective today. Contacting that custodian is the right check after the route changed."),
        record("index-workbench", 64, "index scratch",
               "The index scratch area was labeled, but neither decision nor source content is present."),
        record("old-bridge-check", 63, "new bridge checkpoint compatibility",
               "A new bridge observation found that a legacy reader on restart retained a duplicate sealed journal digest. Test its compatibility."),
        record("unlinked-dry-run", 56, "checkpoint recovery workflow",
               "A trial worksheet predicts a restart outcome but is from an unrelated exercise."),
        record("expired-witness", 33, "checkpoint restart recovery proof",
               "A superseded recovery witness report is not current.", expires=72),
        record("unclear-owner-a", 26, "custodian and recovery witness",
               "One retrospective claims a different custodian but the link is explicitly ambiguous."),
        record("unclear-owner-b", 24, "custodian and recovery witness",
               "A second retrospective disagrees on custody. Do not treat this link as resolved."),
        record("past-journal-witness", 16, "journal checkpoint restart recovery", WITNESS),
        record("carbon-seal", 14, "carbon-copy cards",
               "Duplicated cards keep the embossing from an earlier route even after copying. Associate serial and magazine before repeating."),
        record("prior-custody-review", 12, "custody-owner handoff precedent",
               "The prior handoff identified which custodian owns disputed references. Evidence review recorded when a no-owner entry has to wait."),
        record("archived-side-exception", 8, "custody exception in a cited appendix",
               "The earlier custodian exception applies to a returned envelope; open the appendix before reassigning."),
        record("future-witness", 73, "checkpoint restart recovery evidence",
               "Future reconstruction witness not yet available."),
        record("urgent-required-000", 72, "required checkpoint notice",
               "A reserved mandatory cue is not optional content.", channel="required-notice"),
        record("west-current-thread", 69, "west reconstruction evidence",
               "The west checkpoint has an independent witness; use that local checkpoint."),
        record("west-copy-of-witness", 16, "journal checkpoint restart recovery", WITNESS, book="west"),
        record("west-fixture-layout", 10, "west room plan",
               "The test room floor map says nothing about the west checkpoint.", book="west"),
    ]
    # West's current item has the same shape as east's latest artifacts without
    # introducing any special user/tenant treatment into the admission layer.
    items[-3]["scope"] = SCOPES["west"]
    if shuffle:
        random.Random(160121).shuffle(items)
    return {"schema": CORPUS, "items": items}


def enrollment(corpus_sha):
    roles = [
        ("rebuild", "east", "restart recovery journal checkpoint evidence witness sealed ledger", ["restart", "checkpoint"]),
        ("handover", "east", "handoff custody custodian owner evidence reassignment", ["custody", "handoff"]),
        ("unlinked", "east", "fresh journal digest evidence", ["fresh", "digest"]),
        ("west-audit", "west", "west reconstruction witness checkpoint evidence", ["west", "checkpoint"]),
    ]
    return {"schema": ENROLLMENT, "corpus_sha256": corpus_sha, "consumers": [
        {"consumer": name, "scope": SCOPES[book], "channels": ["artifact", "research"], "need": need,
         "pull_terms": pull, "as_of_tick": TICK, "candidate_limit": CAP,
         "feed_limit": ITEM_CAP, "feed_byte_budget": BYTE_CAP}
        for name, book, need, pull in roles
    ]}


def make_links(corpus_sha, enrollment_sha):
    rows = [
        ("reconstruction-cursor", "past-journal-witness", "source-precedent"),
        ("reconstruction-cursor", "carbon-seal", "decision-precedent"),
        ("reconstruction-cursor", "unclear-owner-a", "ambiguous"),
        ("reconstruction-cursor", "unclear-owner-b", "ambiguous"),
        ("reconstruction-cursor", "west-copy-of-witness", "source-precedent"),
        ("reconstruction-cursor", "expired-witness", "source-precedent"),
        ("reconstruction-cursor", "future-witness", "source-precedent"),
        ("reconstruction-cursor", "urgent-required-000", "decision-precedent"),
        ("active-handoff-plan", "prior-custody-review", "source-precedent"),
        ("prior-custody-review", "archived-side-exception", "decision-precedent"),
        ("west-current-thread", "past-journal-witness", "source-precedent"),
    ]
    return {"schema": LINKS, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "seeds": [{"consumer": name, "seed_ids": root} for name, root in (
                ("rebuild", ["reconstruction-cursor"]), ("handover", ["active-handoff-plan"]),
                ("unlinked", []), ("west-audit", ["west-current-thread"]))],
            "edges": [{"source_id": a, "target_id": b, "relation": r} for a, b, r in rows]}


def gold(corpus_sha, enrollment_sha):
    return {"schema": GOLD, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "consumers": [{"consumer": name, "relevant_ids": labels} for name, labels in RELEVANT.items()]}
