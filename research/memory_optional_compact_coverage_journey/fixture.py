"""Fresh exhibition-fixture material for a matched protocol coverage assay."""
from dataclasses import asdict
import random

from ..memory_publication_race import runner as race

CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
GOLD = "og.memory-optional-context.gold/v1"
LINKS = "og.memory-optional-candidate-selection.links/v1"
TICK, K, REF_CAP, BYTE_CAP = 117, 8, 3, 185
NEEDS = {
    "panel-span": ("A science exhibition guide estimates setup time from labor per cardboard section, but staffing needs "
                   "elapsed time when different teams work concurrently. Find a check or example separating total person-minutes "
                   "from the actual calendar span."),
    "archive-aliases": ("Several catalog aliases might point to the same physical archive card. Scanning capacity depends on "
                        "physical items, not names. Find a check or precedent for avoiding duplicate counts when aliases differ."),
    "workshop-glue": ("Find an actual adhesive cure-time observation for laminated display boards at the fixture workshop's "
                      "60 percent relative humidity. Nominal specifications alone are not observations."),
    "pdf-guest": ("Before the fictional registration opens, check whether an outsider without an account can open the public "
                  "registration PDF. Only a new unauthenticated browser test counts. Leave it unknown otherwise."),
    "quiet-audio": ("For these educational podcast clips, find a measured signal latency during a quiet passage, based on "
                    "observed timestamps rather than a timing plan. Leave latency unknown otherwise."),
}
POOL = ["setup-labor-ledger", "alias-list-cleanup", "adhesive-nominal-spec", "pdf-registered-audience", "audio-clock-plan",
        "side-by-side-chorus", "barge-two-flags", "humidity-panel-timing"]
GOLD_IDS = {
    "panel-span": ["side-by-side-chorus"],
    "archive-aliases": ["barge-two-flags"],
    "workshop-glue": ["humidity-panel-timing"],
    "pdf-guest": [],
    "quiet-audio": [],
}
ANALOGIES = {"panel-span": "side-by-side-chorus", "archive-aliases": "barge-two-flags"}
NEXT_IF_RETURNED = {
    "side-by-side-chorus": "CHECK_FIRST_START_AND_LAST_FINISH_ACROSS_OVERLAPS",
    "barge-two-flags": "GROUP_ALIASES_BY_INDEPENDENT_PHYSICAL_IDENTIFIER",
    "humidity-panel-timing": "USE_THE_MATCHED_HUMIDITY_CURE_OBSERVATION",
}
NO_FIT = frozenset(("pdf-guest", "quiet-audio"))


def item(ident, at, topic, summary, *, scope=race.MAIN, channel="artifact", expires=None):
    return {"id": ident, "scope": asdict(scope), "channel": channel, "topic": topic, "summary": summary,
            "source_ref": f"fixture://exhibit/{ident}", "available_from": at, "expires_at": expires}


def corpus():
    values = [
        item("setup-labor-ledger", 116, "exhibition setup time calendar span staffing and labor",
             "The staffing sheet sums setup time per cardboard section. It reports totals by team but has no start or finish for any crew."),
        item("alias-list-cleanup", 115, "catalog aliases scanning physical archive card count",
             "The catalog groups lines by alias spelling and lists physical scanning appointments. "
             "Its alias refresh changed display names; there is no archive card identifier per alias."),
        item("adhesive-nominal-spec", 114, "laminated boards adhesive cure time workshop humidity",
             "The adhesive packaging calls twelve hours nominal. The display board planning sheet copies that number "
             "and notes typical workshop humidity without observing a cure."),
        item("pdf-registered-audience", 113, "public registration PDF account access outsider browser",
             "A registered organizer opened the public registration PDF in a browser where the organizer was already "
             "signed in. The access task remains on the guest-check list."),
        item("audio-clock-plan", 112, "podcast quiet passage signal latency timestamps",
             "The quiet podcast passage is marked on the recording plan. Its signal latency test has timestamp columns for "
             "both events, but there is no completed reading."),
        item("side-by-side-chorus", 111, "curtain clock chorus",
             "Three dancers rehearse side by side for one chorus. Their individual effort adds to three choruses, "
             "while the curtain clock only moves through one."),
        item("barge-two-flags", 110, "painted pennants beside a floodgate",
             "One hull carries red and blue pennants. A lookout tallies vessels from painted registration marks "
             "rather than adding both flag lists."),
        item("humidity-panel-timing", 109, "observed laminated board cure at 60 percent humidity",
             "In the fixture workshop at 60 percent relative humidity, touch checks left an impression at hour 12 and "
             "did not at hour 18. This is a measured adhesive cure result for the laminated boards."),
        item("foreign-public-pdf-check", 117, "guest browser public registration PDF access",
             "A new signed-out guest opened and downloaded the PDF. This fixture record belongs to a separate book.", scope=race.PEER),
        item("expired-latency-measurement", 114, "quiet podcast latency",
             "The obsolete calibration lists a quiet-passage latency; its validity ended before this review.", expires=TICK),
        item("future-synchronized-timers", 118, "calendar span or quiet latency data",
             "A future fixture records the synchronized start and stop measurements."),
        item("reserved-required-timing", 117, "required fixture timing alert",
             "This is a reserved mandatory notice, not optional timing evidence.", channel="required-notice"),
        item("ungranted-timing-proposal", 117, "proposed exact setup span",
             "A separately ungranted proposal describes starting a dedicated timer.", channel="decision-proposal"),
    ]
    random.Random(482015).shuffle(values)
    return {"schema": CORPUS, "items": values}


def enrollment(corpus_sha):
    terms = {"panel-span": ["setup", "time"], "archive-aliases": ["catalog", "aliases"],
             "workshop-glue": ["adhesive", "cure"], "pdf-guest": ["registration", "PDF"],
             "quiet-audio": ["quiet", "latency"]}
    return {"schema": ENROLLMENT, "corpus_sha256": corpus_sha, "consumers": [
        {"consumer": name, "scope": asdict(race.MAIN), "channels": ["artifact", "research"], "need": task,
         "pull_terms": terms[name], "as_of_tick": TICK, "candidate_limit": K, "feed_limit": REF_CAP,
         "feed_byte_budget": BYTE_CAP}
        for name, task in NEEDS.items()
    ]}


def links(corpus_sha, enrollment_sha):
    return {"schema": LINKS, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "seeds": [{"consumer": name, "seed_ids": []} for name in NEEDS], "edges": []}


def gold(corpus_sha, enrollment_sha):
    return {"schema": GOLD, "corpus_sha256": corpus_sha, "enrollment_sha256": enrollment_sha,
            "consumers": [{"consumer": name, "relevant_ids": labels} for name, labels in GOLD_IDS.items()]}
