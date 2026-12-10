"""Independently fixed fictional required-context roles and source changes."""
from dataclasses import asdict

from ..memory_publication_race import runner as race

A, B = (race.routes.Scope("fable-cohort-restart", key, "r1") for key in ("optical-rack", "plinth-store"))
BOOKS = {A: "rack", B: "plinth"}
TICK = 57
KEY = "prism-shutter-count"
OLD = "Échelon prism tray: 73 shutter apertures."
NEW = "Échelon prism tray: 62 shutter apertures."
OTHER = "Échelon prism tray: 19 shutter apertures."
OLD_EVENT = "prism-check-a1"
CURRENT_REASON = "SUPERSEDED_REQUIRED_DEPENDENCY"

# Enrollment order fixes where the real child is stopped. These identities and
# roles are independent of the existing cohort scale fixture and builder hook.
ROLES = (
    ("direct-rack", A, "rack-release", False, True),
    ("transitive-rack", A, "rack-transfer", False, True),
    ("advisory-rack", A, "rack-paint", True, False),
    ("peer-plinth", B, "rack-release", False, False),
)
SHADOW = {
    "baseline": ("REQUIRED_UNCHANGED",) * 4,
    "fresh_replay": ("INVALIDATION_PENDING", "INVALIDATION_QUEUED", "REQUIRED_UNCHANGED", "REQUIRED_UNCHANGED"),
    "repeat": ("INVALIDATION_PENDING", "INVALIDATION_PENDING", "REQUIRED_UNCHANGED", "REQUIRED_UNCHANGED"),
    "after_explicit_ack": ("INVALIDATION_ACKNOWLEDGED", "INVALIDATION_PENDING",
                           "REQUIRED_UNCHANGED", "REQUIRED_UNCHANGED"),
}


def plan():
    return {"tick": TICK, "source_key": KEY, "source_event": OLD_EVENT, "reason": CURRENT_REASON,
            "exact_bodies": [OLD, NEW, OTHER],
            "roles": [[name, asdict(scope), root, optional, required]
                      for name, scope, root, optional, required in ROLES], "stages": SHADOW}


def frontier(svc, scope):
    c = svc.store.capture(scope, TICK)
    return {"committed_seq": c.committed_seq, "head_sha256": c.head_sha256}


def seed(db, scope):
    with race.writer(db, scope) as svc:
        race.append(svc, scope, OLD_EVENT, KEY, "source", OLD if scope == A else OTHER)
        race.append(svc, scope, "rack-release-1", "rack-release", "decision",
                    "Fictional inspection approves bracket placement.", requires=(OLD_EVENT,))
        if scope == A:
            race.append(svc, scope, "rack-transfer-1", "rack-transfer", "decision",
                        "Fictional shipper follows the bracket plan.", requires=("rack-release-1",))
            race.append(svc, scope, "paint-reference-1", "paint-reference", "source",
                        "A dry azurite sample fits the display base.")
            race.append(svc, scope, "rack-paint-1", "rack-paint", "decision",
                        "Use the azurite reference for the demonstration.", requires=("paint-reference-1",))
        return frontier(svc, scope)


def correct(db):
    with race.writer(db, A) as svc:
        race.append(svc, A, "prism-check-a2", KEY, "revision", NEW, target=OLD_EVENT)
        return frontier(svc, A)
