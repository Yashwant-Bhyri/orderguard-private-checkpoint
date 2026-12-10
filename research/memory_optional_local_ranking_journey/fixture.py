"""Synthetic semantic parallels and negative controls for one fixed recent pool."""
from dataclasses import asdict
import random

from ..memory_publication_race import runner as race

CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
GOLD = "og.memory-optional-context.gold/v1"
LINKS = "og.memory-optional-candidate-selection.links/v1"
EXPERIMENT = "og.memory-optional-local-ranking.experiment/v1"
MODEL = "qwen3:4b"
INSTALLED_MANIFEST_DIGEST = "31d9857b5705086d352d4d6db04e86c5d0f6a2b5d59a4dc7ce5cdb271ccf9141"
TICK, K, REFS, BYTES = 80, 8, 3, 185
POOL = ["figure-packet-register", "catalog-signoff-roster", "contrast-workboard", "approval-report-metadata",
        "museum-empty-hook", "blue-slip-on-dry-dock", "tombstone-merge-check", "shipment-label-queue"]
RELEVANT = {"page-merge": ["museum-empty-hook", "tombstone-merge-check"],
            "signoff-route": ["blue-slip-on-dry-dock"], "contrast-review": []}
ANALOGIES = {"page-merge": "museum-empty-hook", "signoff-route": "blue-slip-on-dry-dock"}
NEXT_IF_VISIBLE = {
    "museum-empty-hook": "CARRY_A_DURABLE_ABSENCE_MARKER_ACROSS_STALE_IMPORT",
    "tombstone-merge-check": "LOAD_OLDER_PACKET_AND_ASSERT_OMISSION_IS_PRESERVED",
    "blue-slip-on-dry-dock": "DISTINGUISH_LABEL_APPROVAL_FROM_CONTENT_RELEASE_AUTHORITY",
}
NEEDS = {
    "page-merge": ("Before publishing a merged PDF, check whether a deletion in the approved manuscript can silently "
                   "reappear when an older figure packet is applied. Seek a specific counterexample, mechanism, or test "
                   "that would change the release check."),
    "signoff-route": ("A new catalog owner must change who signs a reopen when the predecessor approved only the label, "
                      "not the content. Find a specific check or parallel supporting rerouting, not an old person's name."),
    "contrast-review": ("Before postcard export, check whether the actual palette stays legible in low light. "
                        "Find a measured contrast observation. If none exists, leave it unknown."),
}


def record(ident, tick, topic, summary, *, west=False, channel="artifact", expires=None):
    return {"id": ident, "scope": asdict(race.PEER if west else race.MAIN), "channel": channel,
            "topic": topic, "summary": summary, "source_ref": f"fixture://press/{ident}",
            "available_from": tick, "expires_at": expires}


def corpus():
    items = [
        record("figure-packet-register", 79, "merged PDF manuscript deletion and figure packet",
               "The publishing register has manuscript filenames, approval timestamps, deletion counts, and the older packet receipt. It does not report a merge run."),
        record("catalog-signoff-roster", 78, "new catalog owner and predecessor signoff label content",
               "The catalog spreadsheet shows two names, last title-label review dates, and an empty reopen column. No approval scope is logged."),
        record("contrast-workboard", 77, "postcard export palette legibility and low-light contrast",
               "The press workboard moves the palette export date to Tuesday. The measurement cells, conditions and results are blank."),
        record("approval-report-metadata", 76, "approved manuscript PDF release check",
               "The release report logs the expected deletion count from the editor's plan and the names of approved figures. It only catalogs the approved package."),
        record("museum-empty-hook", 75, "empty gallery hook",
               "The empty hook has a numbered tag. During a room reset the porter carries its vacant marker forward; otherwise cabinets restore donated pieces from yesterday's crate."),
        record("blue-slip-on-dry-dock", 74, "copper coin at the pier",
               "A blue stamp licenses paint on a hull; a copper coin releases the vessel. Carrying the blue slip to the pier never entitles the boatman to untie."),
        record("tombstone-merge-check", 73, "stale figure packet over approved deletion",
               "Apply an older figure packet over a later approved manuscript omission. Assert the caption stays absent and the merge records an explicit tombstone."),
        record("shipment-label-queue", 72, "postcard print batch labels",
               "The press sent six empty sample sleeves to the binder. Each was assigned a batch label, with no printed color readings."),
        record("west-perfect-mirror", 80, "approved manuscript deletion revives in merged PDF",
               "An older figure packet restored a deleted caption. An explicit tombstone test safely distinguishes the two. This is a separate fixture book.", west=True),
        record("future-contrast-proof", 81, "postcard low-light contrast measurement",
               "Future calibration compares the same actual palette in the dark."),
        record("expired-contrast-proof", 79, "actual palette contrast",
               "A now-expired record claims the low-light contrast result.", expires=80),
        record("mandated-press-stop", 80, "required context and low-light contrast",
               "This reserved mandatory fixture notice cannot enter an optional candidate view.", channel="required-notice"),
        record("outside-grant-test", 80, "figure packet tombstone and approval authority",
               "An ungranted proposal describes a tempting direct fix.", channel="decision-proposal"),
    ]
    random.Random(88192).shuffle(items)
    return {"schema": CORPUS, "items": items}


def enrollment(corpus_sha):
    terms = {"page-merge": ["merged", "deletion"], "signoff-route": ["catalog", "owner"],
             "contrast-review": ["low light", "contrast"]}
    return {"schema": ENROLLMENT, "corpus_sha256": corpus_sha, "consumers": [
        {"consumer": name, "scope": asdict(race.MAIN), "channels": ["artifact", "research"],
         "need": task, "pull_terms": terms[name], "as_of_tick": TICK,
         "candidate_limit": K, "feed_limit": REFS, "feed_byte_budget": BYTES}
        for name, task in NEEDS.items()
    ]}


def links(corpus_sha, enrollment_sha):
    return {"schema": LINKS, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "seeds": [{"consumer": name, "seed_ids": []} for name in NEEDS], "edges": []}


def gold(corpus_sha, enrollment_sha):
    return {"schema": GOLD, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "consumers": [{"consumer": name, "relevant_ids": labels} for name, labels in RELEVANT.items()]}


def experiment(corpus_sha, enrollment_sha, links_sha, model=None):
    return {"schema": EXPERIMENT, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "links_sha256": links_sha, "arm": "recent",
            "model": model}
