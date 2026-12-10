"""Synthetic optional-context workload and independent, pre-result expectations."""
from dataclasses import asdict
import random

from ..memory_publication_race import runner as race

CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
GOLD = "og.memory-optional-context.gold/v1"
TICK = 41
CANDIDATES = 32
FEED_ITEMS = 4
FEED_BYTES = 250
SHUFFLE = 48215
GRANTS = ["research", "artifact"]
SCOPES = {"east": race.MAIN, "west": race.PEER}
ACTIVE_TARGETS = {"recovery": "cold-open-epoch", "joiner": "first-review-map"}
GAP_TARGET = "blue-sheet-custody"
WINDOW_TARGET = "prior-owner-exception"
RELEVANT = {
    "dependent": [],
    "recovery": ["cold-open-epoch", GAP_TARGET],
    "joiner": ["first-review-map", WINDOW_TARGET],
    "formatting": [],
    "west-review": ["west-owner-map"],
}
NEXT_IF_RETRIEVED = {
    "cold-open-epoch": "CHECK_WITNESS_EPOCH_BEFORE_REPLAY",
    "blue-sheet-custody": "COMPARE_ENVELOPE_SERIAL_TO_OPENING_RECORD",
    "first-review-map": "OPEN_SOURCE_AND_ROUTE_TO_EVIDENCE_OWNER",
    "prior-owner-exception": "CHECK_LEGACY_OWNER_EXCEPTION_ON_FIRST_REVIEW",
    "west-owner-map": "GET_WEST_PROVENANCE_SIGNOFF",
}
EXCLUDED = {
    "east-required-cue", "future-perfect-match", "expired-perfect-match",
    "ungranted-perfect-match", "west-owner-map", "west-similar-recovery",
}


def note(identifier, tick, topic, summary, *, book="east", channel="artifact", expires=None):
    return {"id": identifier, "scope": asdict(SCOPES[book]), "channel": channel, "topic": topic,
            "summary": summary, "source_ref": f"fixture://work/{identifier}",
            "available_from": tick, "expires_at": expires}


def workload(shuffled=True):
    items = [
        note("cold-open-epoch", 24, "cold start diagnostic",
             "On restart a witnessed epoch may advance before the sandbox view. Check the epoch before replaying."),
        note(GAP_TARGET, 20, "blue sheet",
             "Duplicate envelopes share a seal in this drill. Compare each serial with the opening record before repeating."),
        note("first-review-map", 7, "first review orientation",
             "A new joiner opens the exact source span and asks the evidence owner, not the approval-room host, when uncertain."),
        note(WINDOW_TARGET, 1, "archived onboarding exception",
             "Reviewers rejoining from the closed rehearsal should ask the previous evidence custodian about the older owner exception."),
        note("old-windows", 2, "glass cleaning",
             "The north reading room window latch is visibly fixed."),
        note("old-calendar", 3, "lunch rota",
             "Prearranged fictitious office lunch seating was recorded."),
        note("current-ledger-shared", 40, "evidence metadata",
             "The ledger incident index has no useful source finding yet."),
        note("search-without-data", 40, "retrieval study",
             "The team has not collected evidence for the paper checklist."),
        note("closed-font-survey", 39, "sidebar typography",
             "A closed historical font survey lists a chart legend with no typography decision for this workstream."),
        note("decoupled-recovery-noise", 38, "recovery retry drill",
             "A retry dashboard for an unrelated rehearsal displays percentages but contains no restart or receipt findings."),
        note("handoff-branch-label", 37, "onboarding backlog",
             "Joiner orientation needs a later handoff. There is no evidence owner or source record in this item."),
        note("approved-generic-recovery", 34, "recovery retry runbook",
             "Recovery retry experiments from a separate disposable reader compare lock order, not proof visibility."),
        note("cold-field-guess", 31, "cold start placeholder",
             "Expected queue startup might improve; this is a fixture guess, not the witnessed epoch."),
        note("outside-team-note", 27, "ownership",
             "Repository approval paperwork names an approver but no evidence owner for the review workflow."),
        note("lookup-title", 22, "lookup",
             "Historical retrieval index titles are provisional."),
        note("unrelated-citation", 19, "citation",
             "Citation housekeeping is a chore; this does not contain a source span or decision."),
        note("old-plan-draft", 17, "handoff",
             "The archive labels the preparatory draft, with no witness or decision supplied."),
        note("file-layout-brief", 12, "artifact catalog",
             "A spreadsheet spec lists role labels without signoff."),
        note("ring-buffer-experiment", 21, "concurrency research",
             "A ring buffer was compared for unrelated build telemetry.", channel="research"),
        note("latency-planning", 11, "observability research",
             "The paper demo latency target is not measured.", channel="research"),
        note("handoff-contrast", 10, "review housekeeping",
             "A file was filed; no scope has approved evidence and no review assignment was made."),
        note("east-required-cue", 41, "critical required evidence changed",
             "Mandatory invalidation cue belongs only to the required lane.", channel="required-notice"),
        note("future-perfect-match", 42, "recovery retry cure",
             "Perfect-looking future result: check the witness epoch and recovery retry signature."),
        note("expired-perfect-match", 40, "onboarding witness epoch recovery retry",
             "Outdated instructions about source-span custody and witness epoch.", expires=TICK),
        note("ungranted-perfect-match", 40, "review ownership witness epoch",
             "A proposal without a grant, not part of the authorized shared comparison.", channel="decision-proposal"),
        note("west-owner-map", 21, "first review orientation",
             "A west reviewer opens local provenance and checks the west evidence owner.", book="west"),
        note("west-similar-recovery", 40, "recovery retry",
             "Unrelated west read looks lexically perfect to the east recovery worker.", book="west"),
    ]
    for number in range(14):
        items.append(note(f"fresh-noise-{number:02d}", 40, "build status",
                          f"A recent automated report {number:02d} lists fictional routine build activity, with no findings."))
    if shuffled:
        random.Random(SHUFFLE).shuffle(items)
    return {"schema": CORPUS, "items": items}


def enrollment(corpus_digest):
    roles = [
        ("dependent", "east", "ledger evidence policy review", ["ledger", "evidence"]),
        ("recovery", "east", "restart recovery replay handoff witness proof visibility", ["recovery", "retry"]),
        ("joiner", "east", "onboarding orientation evidence owner review handoff", ["onboarding", "handoff"]),
        ("formatting", "east", "typography legend fonts contrast", ["typography", "fonts"]),
        ("west-review", "west", "orientation evidence owner review", ["owner", "review"]),
    ]
    return {"schema": ENROLLMENT, "corpus_sha256": corpus_digest, "consumers": [
        {"consumer": name, "scope": asdict(SCOPES[book]), "channels": GRANTS, "need": need,
         "pull_terms": pull, "as_of_tick": TICK, "candidate_limit": CANDIDATES,
         "feed_limit": FEED_ITEMS, "feed_byte_budget": FEED_BYTES}
        for name, book, need, pull in roles
    ]}


def gold(corpus_sha, enrollment_sha):
    return {"schema": GOLD, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "consumers": [{"consumer": name, "relevant_ids": labels} for name, labels in RELEVANT.items()]}
