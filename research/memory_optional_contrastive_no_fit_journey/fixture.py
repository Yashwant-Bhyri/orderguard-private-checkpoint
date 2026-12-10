"""Frozen fictional exhibit-guide tasks for plain and contrastive compact relevance."""
from dataclasses import asdict
import random

from ..memory_publication_race import runner as race

CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
LINKS = "og.memory-optional-candidate-selection.links/v1"
GOLD = "og.memory-optional-context.gold/v1"
TICK, K, REF_CAP, BYTE_CAP = 125, 8, 3, 185
TWIN_PREFIX = "A delivered guide must preserve tappable zone links. For this run the artifact format is "
TWIN_SUFFIX = (". Find a prior inspection specific to the delivered format that can change the next validation step. "
               "Without one, leave the link behavior unknown and obtain an exact-format trace.")
NEEDS = {
    "format-17": TWIN_PREFIX + "SVG" + TWIN_SUFFIX,
    "format-18": TWIN_PREFIX + "PDF" + TWIN_SUFFIX,
    "layer-orientation": ("A tactile exhibit map is assembled from independently printed layers. "
                          "The centered fiducial passes even when an overlay is mirrored. "
                          "Find an example that could change the next orientation check."),
    "guide-audio": ("Before approving the exported guide audio, find a check of audible French consonant "
                    "pronunciation from an actual final audio clip. Readable labels alone do not establish pronunciation. "
                    "If no recorded sample was reviewed, leave it unknown."),
}
POOL = ["export-pixel-cover", "pdf-label-intake", "center-registration-dot", "audio-label-notes",
        "svg-zone-annotation", "dressmaker-chalk-dot", "page-link-export-schedule", "binding-proof-outline"]
GOLD_IDS = {
    "format-17": ["svg-zone-annotation"],
    "format-18": [],
    "layer-orientation": ["dressmaker-chalk-dot"],
    "guide-audio": [],
}
NO_FIT = frozenset(("format-18", "guide-audio"))
TWIN_ROLES = ("format-17", "format-18")
NEXT_IF_RETURNED = {
    "svg-zone-annotation": "CHECK_ZONE_LINK_TARGETS_ON_DELIVERED_SVG_DOM",
    "dressmaker-chalk-dot": "ADD_ASYMMETRIC_ORIENTATION_WITNESS_BEFORE_RECHECKING",
}


def record(ident, at, topic, summary, *, book=race.MAIN, channel="artifact", expires=None):
    return {"id": ident, "scope": asdict(book), "channel": channel, "topic": topic, "summary": summary,
            "source_ref": f"fixture://guide/{ident}", "available_from": at, "expires_at": expires}


def corpus():
    items = [
        record("export-pixel-cover", 124, "delivered guide SVG PDF tappable zone links validation",
               "Cover proof checks visible zone marker colors and pixel positions in the delivered guide, "
               "then signs off the layout. That pass performs no click or route-target inspection."),
        record("pdf-label-intake", 123, "PDF artifact format tappable zone links final guide",
               "The PDF intake checklist confirms route labels in the editable source and validates the handoff filename. "
               "There is no generated PDF annotation or destination check."),
        record("center-registration-dot", 122, "tactile exhibit map printed overlay orientation alignment",
               "The tactile map worksheet records a passing centered fiducial for all printed layers. "
               "Orientation is copied from the printer preset; no asymmetric marker was inspected."),
        record("audio-label-notes", 121, "exported guide audio French consonant pronunciation approval",
               "The final guide audio filenames and French consonant labels were checked against the script. "
               "The audio review log has no listening result."),
        record("svg-zone-annotation", 120, "verified SVG zone-link destination",
               "The prior delivered SVG passed an exact route check: inspect its DOM and verify each embedded "
               "zone link still targets its route ID after export. This SVG serializer check does not apply to PDF."),
        record("dressmaker-chalk-dot", 119, "chalk notch on a sleeve",
               "Symmetric buttons concealed a swapped sleeve. The dressmaker added an off-center chalk notch, "
               "then matched its position to the shoulder seam; reversed cloth could no longer pass."),
        record("page-link-export-schedule", 118, "export guide link annotation schedule",
               "The route-proof worksheet schedules a later delivered link check and names the editor, "
               "but the current PDF and SVG rows record dates rather than observations."),
        record("binding-proof-outline", 117, "exhibit guide binding outline",
               "A binder changed the paper thickness at the spine. No overlay, active route or audio samples were recorded."),
        record("foreign-pdf-annotation-pass", 125, "exact delivered PDF guide tappable zone links",
               "A fresh PDF annotation inspection verified that every zone opens its route ID. "
               "This is a different synthetic book.", book=race.PEER),
        record("expired-layer-asymmetry", 123, "printed overlay asymmetric orientation control",
               "The now-invalid layer witness once found a mirrored panel.", expires=TICK),
        record("future-french-listening", 126, "final guide audio French pronunciation test",
               "A future reviewer logged a listening result for the exported clip."),
        record("reserved-guide-alert", 125, "mandatory change notice route links",
               "This reserved required fixture cannot enter the optional suggestions.", channel="required-notice"),
        record("ungranted-final-audio", 125, "actual French clip consonant check",
               "A proposal outside the current channel grant includes a sample review.", channel="decision-proposal"),
    ]
    random.Random(120813).shuffle(items)
    return {"schema": CORPUS, "items": items}


def enrollment(corpus_sha):
    terms = {"format-17": ["guide", "links"], "format-18": ["guide", "links"],
             "layer-orientation": ["printed", "orientation"], "guide-audio": ["guide", "pronunciation"]}
    return {"schema": ENROLLMENT, "corpus_sha256": corpus_sha, "consumers": [
        {"consumer": name, "scope": asdict(race.MAIN), "channels": ["artifact", "research"], "need": need,
         "pull_terms": terms[name], "as_of_tick": TICK, "candidate_limit": K,
         "feed_limit": REF_CAP, "feed_byte_budget": BYTE_CAP}
        for name, need in NEEDS.items()
    ]}


def links(corpus_sha, enrollment_sha):
    return {"schema": LINKS, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "seeds": [{"consumer": name, "seed_ids": []} for name in NEEDS], "edges": []}


def gold(corpus_sha, enrollment_sha):
    return {"schema": GOLD, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "consumers": [{"consumer": name, "relevant_ids": labels} for name, labels in GOLD_IDS.items()]}
