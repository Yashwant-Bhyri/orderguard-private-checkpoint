"""Fully fictional scopes and oracle for recovery when writer advances."""
from dataclasses import asdict

from ..memory_publication_race import runner as race

A, B = (race.routes.Scope("fable-advanced-cut", book, "second") for book in ("print-store", "binding-room"))
BOOKS = {A: "print", B: "binding"}
INITIAL_TICK, OBSERVED_TICK = 70, 74
KEY, OLD_ID = "spare-stencil-count", "stencil-census-initial"
VALUES = ("Órbita stencil register: 88 spares.", "Órbita stencil register: 71 spares.",
          "Órbita stencil register: 54 spares.", "Órbita stencil register: 106 spares.")
NEXT_IDS = ("stencil-census-first", "stencil-census-second")
REASON = "SUPERSEDED_REQUIRED_DEPENDENCY"

# An independent direct/transitive pair, with a nonauthority read in A and a
# genuinely different scope sharing the same claim key.
ROLES = (
    ("print-examiner", A, "admit-worktable", "direct"),
    ("print-stager", A, "stage-library-box", "transitive"),
    ("print-illustrator", A, "match-binding-color", "optional_only"),
    ("binding-inspector", B, "admit-worktable", "foreign_book"),
)
OK, GAP = "REQUIRED_UNCHANGED", "OBSERVATION_UNAVAILABLE"
QUEUED, PENDING = "INVALIDATION_QUEUED", "INVALIDATION_PENDING"
EXPECTED = {
    "initial": [OK, OK, OK, OK],
    "ahead_lag": [GAP, GAP, GAP, OK],
    "newest_restart": [QUEUED, QUEUED, OK, OK],
    "newest_repeat": [PENDING, PENDING, OK, OK],
    "clock_rewind": [GAP, GAP, GAP, GAP],
}


def plan():
    return {"archive_tick": INITIAL_TICK, "observe_tick": OBSERVED_TICK, "rewind_tick": OBSERVED_TICK - 1,
            "claim": KEY, "initial_event": OLD_ID, "revisions": NEXT_IDS, "exact_bodies": VALUES,
            "roles": [[name, asdict(scope), root, tag] for name, scope, root, tag in ROLES],
            "status_oracle": EXPECTED, "reason": REASON}


def frontier(svc, scope):
    c = svc.store.capture(scope, INITIAL_TICK)
    return {"committed_seq": c.committed_seq, "head_sha256": c.head_sha256}


def seed(db, scope):
    with race.writer(db, scope) as svc:
        race.append(svc, scope, OLD_ID, KEY, "source", VALUES[0] if scope == A else VALUES[3])
        race.append(svc, scope, "worktable-1", "admit-worktable", "decision",
                    "The fictional reader approves one dry paper stack.", requires=(OLD_ID,))
        if scope == A:
            race.append(svc, scope, "library-box-1", "stage-library-box", "decision",
                        "The fictional clerk follows the stock decision for staging.", requires=("worktable-1",))
            race.append(svc, scope, "color-note-1", "binding-color", "source",
                        "Use the faded blue cover on the exhibit mock-up.")
            race.append(svc, scope, "illustrate-1", "match-binding-color", "decision",
                        "The fictional illustrator selects the reference swatch.", requires=("color-note-1",))
        return frontier(svc, scope)


def advance(db, index):
    with race.writer(db, A) as svc:
        race.append(svc, A, NEXT_IDS[index], KEY, "revision", VALUES[index + 1],
                    target=OLD_ID if index == 0 else NEXT_IDS[0])
        return frontier(svc, A)
