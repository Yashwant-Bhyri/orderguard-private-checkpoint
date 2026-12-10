"""Independent fictional scope, ordinals and exact ACK ownership oracle."""
from dataclasses import asdict, dataclass

from ..memory_publication_race import runner as race

PRIMARY, SIBLING = "draft-reviewer", "margin-reviewer"
ROOTS = {PRIMARY: "assemble-index", SIBLING: "label-spine"}
REASON = "SUPERSEDED_REQUIRED_DEPENDENCY"
EVENT = "og.memory-required-context.event/v1"
OLD, NEW, PEER = "older-primary", "newest-primary", "newest-sibling"


@dataclass(frozen=True)
class Scenario:
    tag: str
    book: str
    scope: race.routes.Scope
    tick: int
    values: tuple[str, ...]
    order: tuple[str, str]


def cases():
    return (
        Scenario("folio", "folio", race.routes.Scope("fable-ack-reviewer", "folio", "exhibit"), 87,
                 ("Àlbum former index 42", "Àlbum revision index 35", "Àlbum current index 31",
                  "Márgen spine spacing 18", "Márgen corrected spine spacing 16"),
                 (PRIMARY, SIBLING)),
        Scenario("twill", "twill", race.routes.Scope("fable-ack-reviewer", "twill", "exhibit"), 92,
                 ("Étoffe former sample 64", "Étoffe revision sample 52", "Étoffe current sample 47",
                  "Cótton label spacing 23", "Cótton corrected label spacing 20"),
                 (SIBLING, PRIMARY)),
    )


def plan():
    return {"cases": [asdict(scenario) for scenario in cases()], "roots": ROOTS, "reason": REASON,
            "expected": {"first_cut_pending": [[OLD], []], "pre_ack_pending": [[OLD, NEW], [PEER]],
                         "after_ack_pending": [[OLD], [PEER]], "only_acknowledged": NEW,
                         "unknown_or_sibling_id_in_primary": "REFUSED", "current_observe_is_not_inbox_summary": True}}


def frontier(svc, scenario):
    cut = svc.store.capture(scenario.scope, scenario.tick)
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}


def seed(path, scenario):
    with race.writer(path, scenario.scope) as w:
        add = lambda *args, **kw: race.append(w, scenario.scope, *args, **kw)
        add("index-v0", "index-quantity", "source", scenario.values[0])
        add("spine-v0", "label-interval", "source", scenario.values[3])
        add("index-decision", ROOTS[PRIMARY], "decision", "Assemble the fictional exhibit index.",
            requires=("index-v0",))
        add("spine-decision", ROOTS[SIBLING], "decision", "Attach a spine label to the trial book.",
            requires=("spine-v0",))
        return frontier(w, scenario)


def revision(path, scenario, step):
    with race.writer(path, scenario.scope) as w:
        if step == 1:
            race.append(w, scenario.scope, "index-v1", "index-quantity", "revision",
                        scenario.values[1], target="index-v0")
        elif step == 2:
            race.append(w, scenario.scope, "index-v2", "index-quantity", "revision",
                        scenario.values[2], target="index-v1")
            race.append(w, scenario.scope, "spine-v1", "label-interval", "revision",
                        scenario.values[4], target="spine-v0")
        else:
            raise ValueError("unplanned fixture revision")
        return frontier(w, scenario)
