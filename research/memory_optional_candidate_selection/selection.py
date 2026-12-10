"""Two equal-budget candidate arms before the same shadow optional rankers."""
from dataclasses import asdict

from ..memory_optional_context import router


LINKS = "og.memory-optional-candidate-selection.links/v1"
RESULT = "og.memory-optional-candidate-selection.result/v1"
RELATIONS = frozenset(("source-precedent", "decision-precedent"))
EDGE_MAX = 4096
SEED_MAX = 16


def load_links(path, pin, corpus, consumers, corpus_sha, enrollment_sha):
    """Load separately host-pinned sparse metadata; never give it to the scorer."""
    obj = router._pinned(path, pin, 2 * 1024 * 1024)
    router._fields(obj, "schema corpus_sha256 enrollment_sha256 seeds edges")
    if (obj["schema"] != LINKS or obj["corpus_sha256"] != corpus_sha
            or obj["enrollment_sha256"] != enrollment_sha):
        raise router.Refused("links are not pinned to exact fixtures")
    ids, enrolled = {item.id for item in corpus}, {cfg.consumer for cfg in consumers}
    seeds = {}
    for row in router._list(obj["seeds"], router.MAX_CONSUMERS, 1):
        router._fields(row, "consumer seed_ids")
        who = router._match(row["consumer"])
        source_ids = tuple(router._match(x) for x in router._list(row["seed_ids"], SEED_MAX))
        if who not in enrolled or who in seeds or set(source_ids) - ids or len(set(source_ids)) != len(source_ids):
            raise router.Refused("invalid sparse anchor configuration")
        seeds[who] = frozenset(source_ids)
    if set(seeds) != enrolled:
        raise router.Refused("with or without anchors, every consumer is explicit")
    arcs, seen, contested = {}, set(), set()
    for row in router._list(obj["edges"], EDGE_MAX):
        router._fields(row, "source_id target_id relation")
        old_from, old_to = (router._match(row[k]) for k in ("source_id", "target_id"))
        relation = router._match(row["relation"])
        edge = (old_from, old_to, relation)
        if (old_from not in ids or old_to not in ids or old_from == old_to
                or relation not in RELATIONS | {"ambiguous"} or edge in seen):
            raise router.Refused("invalid sparse link")
        seen.add(edge)
        if relation in RELATIONS:
            arcs.setdefault(old_from, set()).add(old_to)
        else:
            contested.add((old_from, old_to))
    for source, target in contested:
        if source in arcs:
            arcs[source].discard(target)
    return seeds, arcs


def candidate_pools(eligible, consumer, anchors, arcs):
    """Recent + at most one-quarter typed earlier, single-hop and scope-safe."""
    cap = consumer.candidate_limit
    recent = eligible[:cap]
    if cap < 2 or len(eligible) <= cap:
        return recent, recent, ()
    normal_ids = {item.id for item in recent}
    available = {item.id for item in eligible}
    # Endpoints must already be eligible under independent host enrollment.
    # Anchors additionally must be in the bounded current control window. No
    # transitive crawl or inference upgrades an ambiguous item into a precedent.
    relevant_ids = {target for source in anchors & normal_ids for target in arcs.get(source, ())
                    if target in available and target not in normal_ids}
    quota = max(1, cap // 4)  # at least one recent slot remains
    old = tuple(item for item in eligible[cap:] if item.id in relevant_ids)[:quota]
    return recent, recent[:cap - len(old)] + old, old


def observe(corpus, consumers, seeds, arcs, scorer=router.baseline_score):
    outcomes, admitted = [], {}
    for consumer in consumers:
        eligible = router.eligible(corpus, consumer)
        recent, linked, old = candidate_pools(eligible, consumer, seeds[consumer.consumer], arcs)
        arms = {}
        for arm, pool, history in (("recent", recent, ()), ("linked", linked, old)):
            arms[arm] = {"candidate_ids": [item.id for item in pool], "candidate_count": len(pool),
                         "historical_ids": [item.id for item in history],
                         "routes": router.route_pool(pool, consumer, scorer)}
        outcomes.append({"consumer": consumer.consumer, "scope": asdict(consumer.scope),
                         "eligible_count": len(eligible), "candidate_limit": consumer.candidate_limit, "arms": arms})
        admitted[consumer.consumer] = frozenset(item.id for item in eligible)
    return outcomes, admitted


def annotate(outcomes, admitted, path, pin, corpus_sha, enrollment_sha):
    labels = router.load_gold(admitted, path, pin, corpus_sha, enrollment_sha)
    for outcome in outcomes:
        truth = labels[outcome["consumer"]]
        for arm in outcome["arms"].values():
            arm["candidate_metrics"] = router.comparison_metrics(arm["candidate_ids"], truth)
            arm["metrics"] = router.route_metrics(arm["routes"], truth)
    return outcomes


def result(status, consumers=()):
    return {**router.result(status, consumers), "schema": RESULT}
