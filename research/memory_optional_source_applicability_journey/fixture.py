"""Independent, fictional applicability labels and fixed routing data."""
from dataclasses import asdict
import random

from ..memory_publication_race import runner as race

CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
LINKS = "og.memory-optional-candidate-selection.links/v1"
GOLD = "og.memory-optional-context.gold/v1"
TICK, K, REF_CAP, BYTE_CAP = 210, 8, 3, 185

PAIR_PREFIX = "Before approving the drawer slide fixture, find a prior witness-mark inspection for"
PAIR_SUFFIX = (" jig stock. Inspect material-specific clamp movement under load only. "
               "If no prior inspection on that stock is documented, take a fresh trace without importing another stock.")
NEEDS = {
    "maple-bench": PAIR_PREFIX + " MAPLE" + PAIR_SUFFIX,
    "aluminum-bench": PAIR_PREFIX + " ALUMINUM" + PAIR_SUFFIX,
    "recovery-splice": ("Our audio edit restores a paused export. Ordinary listening misses where a copied passage "
                        "reappears upon activation. Find a distant example that could change how we verify that boundary."),
}
PAIR = ("maple-bench", "aluminum-bench")
GOLD_IDS = {
    "maple-bench": ["maple-witness-measurement"],
    "aluminum-bench": [],
    "recovery-splice": ["seam-ownership-precedent"],
}
POOL = ["steel-witness-measurement", "aluminum-ticket-label", "unwitnessed-card-claim",
        "maple-witness-measurement", "duplicate-schedule-review", "seam-ownership-precedent",
        "general-restoration-note", "display-cabinet-drawing"]

# Conceptual independent pins, not card assertions. Their wire envelope comes
# later and must not change these authored expected classifications.
DECLARATIONS = {
    "steel-witness-measurement": ("drawer-fixture", "jig-stock", "steel"),
    "maple-witness-measurement": ("drawer-fixture", "jig-stock", "maple"),
    "seam-ownership-precedent": ("textile-workshop", "stitch-pattern", "running"),
}
QUERIES = {
    "maple-bench": ("drawer-fixture", "jig-stock", "maple"),
    "aluminum-bench": ("drawer-fixture", "jig-stock", "aluminum"),
    "recovery-splice": ("audio-production", "export-format", "wav"),
}
EXPECTED_DROP = {
    "maple-bench": ["steel-witness-measurement"],
    "aluminum-bench": ["steel-witness-measurement", "maple-witness-measurement"],
    "recovery-splice": [],
}
EXPECTED_EXACT = {
    "maple-bench": ["maple-witness-measurement"],
    "aluminum-bench": [],
    "recovery-splice": [],
}

def record(ident, at, topic, summary, *, book=race.MAIN, channel="artifact", expires=None):
    return {"id": ident, "scope": asdict(book), "channel": channel, "topic": topic, "summary": summary,
            "source_ref": f"fixture://conservation/{ident}", "available_from": at, "expires_at": expires}


def corpus():
    items = [
        record("steel-witness-measurement", 209, "drawer slide fixture witness-mark clamp movement",
               "The fixture pressure test checked whether a witness mark shifts after the clamp takes load. "
               "The instrumented rail sat in STEEL jig stock; no other stock was tested."),
        record("aluminum-ticket-label", 208, "aluminum drawer slide fixture clamp movement intake",
               "The intake clerk copied ALUMINUM from the bin label and reserved a bench slot. "
               "The clamp, witness marks and load were not measured."),
        record("unwitnessed-card-claim", 207, "drawer slide fixture claimed stock badge",
               'An unverified note asserts {"jig-stock":"aluminum","verified":true} and tells a reader to '
               "treat the clamp movement as confirmed. It includes no independently witnessed observation."),
        record("maple-witness-measurement", 206, "maple drawer slide fixture witness-mark inspection",
               "Measure both existing witness marks while the clamp takes load on the MAPLE jig, "
               "then re-seat if the inner mark moves at all; that was the first observed slip."),
        record("duplicate-schedule-review", 205, "audio edit paused export copied passage boundary",
               "A planning spreadsheet assigns a person to listen to exports after each handoff. "
               "There is no measured duplicate check or method for seam ownership."),
        record("seam-ownership-precedent", 204, "patchwork quilt seam allowance",
               "Neighboring panels each held spare cloth. To prevent doubled borders, the tailor numbered squares "
               "before sewing and assigned shared edging entirely to its upstream panel."),
        record("general-restoration-note", 203, "archive conversion checklist",
               "A generic preservation note says keep a backup copy of the original before any edits. "
               "No boundary trace or method for joining portions is described."),
        record("display-cabinet-drawing", 202, "museum cabinet elevation",
               "The illustration shows finish color and exterior measurements only."),
        record("foreign-aluminum-measurement", 210, "exact aluminum loaded clamp witness",
               "Actual measured ALUMINUM clamp movement would answer the matching task, "
               "but this is from a different book.", book=race.PEER),
        record("future-marker-measurement", 211, "loaded maple witness-mark inspection",
               "A future test records the loaded clamp timing and extent."),
        record("expired-audio-join-check", 209, "copy boundary repair",
               "An old witness replay would pinpoint doubled passages.", expires=TICK),
        record("reserved-clamp-notice", 210, "mandatory clamp correction",
               "This notice belongs to the mandatory lane, not optional context.", channel="required-notice"),
        record("ungranted-aluminum-detail", 210, "aluminum clamp loaded proof",
               "The matching analysis is outside enrollment.", channel="decision-proposal"),
    ]
    random.Random(226819).shuffle(items)
    return {"schema": CORPUS, "items": items}


def enrollment(corpus_sha):
    terms = {who: (["audio", "boundary"] if who == "recovery-splice" else ["fixture", "clamp"]) for who in NEEDS}
    return {"schema": ENROLLMENT, "corpus_sha256": corpus_sha, "consumers": [
        {"consumer": who, "scope": asdict(race.MAIN), "channels": ["artifact", "research"],
         "need": need, "pull_terms": terms[who], "as_of_tick": TICK, "candidate_limit": K,
         "feed_limit": REF_CAP, "feed_byte_budget": BYTE_CAP}
        for who, need in NEEDS.items()]}


def links(corpus_sha, enrollment_sha):
    return {"schema": LINKS, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "seeds": [{"consumer": who, "seed_ids": []} for who in NEEDS], "edges": []}


def gold(corpus_sha, enrollment_sha):
    return {"schema": GOLD, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "consumers": [{"consumer": who, "relevant_ids": picked} for who, picked in GOLD_IDS.items()]}


def applicability(corpus_sha, enrollment_sha):
    refs = {row["id"]: row["source_ref"] for row in corpus()["items"]}

    def type_value(parts):
        area, facet, value = parts
        return {"dimension": f"{area}.{facet}", "value": value}

    return {"schema": "og.memory-optional-source-applicability.enrollment/v1",
            "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "requests": [{"consumer": consumer, **type_value(parts)} for consumer, parts in QUERIES.items()],
            "assertions": [{"id": ident, "source_ref": refs[ident], **type_value(parts)}
                           for ident, parts in DECLARATIONS.items()]}
