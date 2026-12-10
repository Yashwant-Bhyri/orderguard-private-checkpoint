"""Independent synthetic action-fit labels. Freeze inputs before inference."""
from dataclasses import asdict
import random

from ..memory_publication_race import runner as race

CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
GOLD = "og.memory-optional-context.gold/v1"
LINKS = "og.memory-optional-candidate-selection.links/v1"
TICK, K, REF_CAP, BYTE_CAP = 105, 8, 3, 185
NEEDS = {
    "queue-cohort": ("A museum wants to decide whether a third volunteer desk is necessary. The average check-in wait is "
                     "improving among visitors who complete the process, but people may leave the line. Find one basis for "
                     "checking whether the apparent improvement is real before adding or removing a desk."),
    "appointment-identity": ("Two pickup appointments have the same printed local time when the November clock changes. "
                             "Find a concrete check to distinguish the appointments before treating either as a duplicate."),
    "gallery-quiet": ("Before choosing a quieter opening hour, find an actual decibel measurement from the front gallery "
                      "taken after the door fan starts. Leave the value unknown without a measurement."),
    "caption-proof": ("Before switching print services, check whether the exported PDF preserves connected Arabic caption "
                      "shaping. Find a checked glyph sample or measured rendering result, not merely translation or approval."),
}
POOL = ["finished-wait-average", "november-calendar-print", "gallery-fan-work-order", "caption-export-style-review",
        "judging-only-survivors", "divisions-badge-number", "checked-arabic-sample", "weekend-crew-map"]
GOLD_IDS = {
    "queue-cohort": ["judging-only-survivors"],
    "appointment-identity": ["divisions-badge-number"],
    "gallery-quiet": [],
    "caption-proof": ["checked-arabic-sample"],
}
ANALOGIES = {"queue-cohort": "judging-only-survivors", "appointment-identity": "divisions-badge-number"}
NEXT_IF_RETURNED = {
    "judging-only-survivors": "COUNT_DEPARTURES_AND_RECHECK_COMPLETE_ARRIVAL_COHORT",
    "divisions-badge-number": "CHECK_COMPOUND_ID_AND_CLOCK_OFFSET_BEFORE_DEDUPLICATING",
    "checked-arabic-sample": "COMPARE_EXPORTED_GLYPHS_TO_CHECKED_SHAPING_REFERENCE",
}
NO_FIT = "gallery-quiet"


def entry(ident, tick, summary, topic, *, book=race.MAIN, channel="artifact", expires=None):
    return {"id": ident, "scope": asdict(book), "channel": channel, "topic": topic, "summary": summary,
            "source_ref": f"fixture://gallery/{ident}", "available_from": tick, "expires_at": expires}


def corpus():
    rows = [
        entry("finished-wait-average", 104,
              "The museum desk dashboard averages check-in wait for visitors with a completed ticket. "
              "Average time improved after a third volunteer desk was advertised; counters track completed visits.",
              "museum check-in wait volunteer desk averages"),
        entry("november-calendar-print", 103,
              "The November pickup appointments calendar prints local time in a wider column. "
              "The duplicate appointment worksheet groups by the visible clock label and counts each group.",
              "November clock pickup appointments duplicate printed local time"),
        entry("gallery-fan-work-order", 102,
              "The front gallery opening hour work order marks when the door fan starts. "
              "It assigns the decibel check to the morning desk; the result cell is blank.",
              "front gallery opening hour door fan decibel measurement"),
        entry("caption-export-style-review", 101,
              "The print service adopted approved Arabic caption translations for the exported PDF. "
              "The review lists the target fonts and Arabic style order; all string entries have a signoff date.",
              "exported PDF connected Arabic caption shaping print service"),
        entry("judging-only-survivors", 100,
              "At a houseplant contest, only thriving pots reached judging. "
              "Inspect the compost bin and count failed entries before praising the fertilizer.",
              "prizewinning pots and compost"),
        entry("divisions-badge-number", 99,
              "An exhibition badge repeats its serial across divisions. "
              "A marshal pairs the serial with the coloured band before tallying entrants; either field alone is ambiguous.",
              "serial bands across divisions"),
        entry("checked-arabic-sample", 98,
              "A checked fixture compares the exported PDF Arabic caption against verified connected glyph shaping. "
              "The expected and actual glyph sequences match on the checked row.",
              "tested PDF sample Arabic joined glyphs"),
        entry("weekend-crew-map", 97,
              "The weekend roster moves one guide to the mezzanine and records a late parcel collection. "
              "Its room plan has no readings or export checks.",
              "weekend museum crew map"),
        entry("foreign-perfect-quiet-test", 105,
              "The front gallery measured 42 decibels after the door fan started. This is a different synthetic book.",
              "front gallery low noise decibel result", book=race.PEER),
        entry("expired-decibel-test", 103,
              "The old calibration sheet has a front gallery result; this source is no longer current.",
              "decibel measurement from front gallery", expires=105),
        entry("future-caption-curve", 106,
              "The future print proof includes glyph-level Arabic connected shaping comparisons.",
              "strong future caption report"),
        entry("reserved-required-restart", 105,
              "A mandatory fixture cue cannot be presented as optional material.",
              "reserved required context", channel="required-notice"),
        entry("ungranted-duplication-study", 105,
              "A proposed future study would compare clock offsets before dropping duplicate-like slots.",
              "realistic local time identity proposal", channel="decision-proposal"),
    ]
    random.Random(73017).shuffle(rows)
    return {"schema": CORPUS, "items": rows}


def enrollment(corpus_sha):
    pulls = {"queue-cohort": ["check-in", "wait"], "appointment-identity": ["pickup", "local time"],
             "gallery-quiet": ["gallery", "decibel"], "caption-proof": ["Arabic", "caption"]}
    return {"schema": ENROLLMENT, "corpus_sha256": corpus_sha, "consumers": [
        {"consumer": role, "scope": asdict(race.MAIN), "channels": ["artifact", "research"],
         "as_of_tick": TICK, "need": need, "pull_terms": pulls[role],
         "candidate_limit": K, "feed_limit": REF_CAP, "feed_byte_budget": BYTE_CAP}
        for role, need in NEEDS.items()
    ]}


def links(corpus_sha, enrollment_sha):
    return {"schema": LINKS, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "seeds": [{"consumer": name, "seed_ids": []} for name in NEEDS], "edges": []}


def gold(corpus_sha, enrollment_sha):
    return {"schema": GOLD, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "consumers": [{"consumer": role, "relevant_ids": ids} for role, ids in GOLD_IDS.items()]}
