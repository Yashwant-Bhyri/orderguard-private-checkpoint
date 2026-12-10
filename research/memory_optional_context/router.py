"""Offline shadow-only context suggestions. No inbox, delivery or evidence interfaces."""
from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import unicodedata


CORPUS = "og.memory-optional-context.corpus/v1"
ENROLLMENT = "og.memory-optional-context.enrollment/v1"
GOLD = "og.memory-optional-context.gold/v1"
RESULT = "og.memory-optional-context.result/v1"
CHANNELS = frozenset(("research", "artifact", "decision-proposal"))
RESERVED = "required-notice"
METHODS = ("pull", "broadcast", "topical")
MAX_ITEMS = 1024
MAX_CONSUMERS = 32
MAX_CANDIDATES = 256
MAX_FEED_ITEMS = 32
MAX_FEED_BYTES = 32768
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
SOURCE_REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/@#-]{0,255}")
PROOF = re.compile(r"[a-f0-9]{64}")
WORD = re.compile(r"[^\W_]+")
STOP = frozenset(("and", "for", "the", "with", "this", "that", "from", "into", "new",
                  "is", "to", "of", "on", "how", "a", "an", "our", "we", "can", "at", "about"))


def _terms(text):
    return tuple(WORD.findall(unicodedata.normalize("NFKC", text).casefold()))


# Fixed before any labels. Small vocabulary to make exactly where the proxy
# helps (and misreads beyond lexical overlap) visible and reproducible.
ALIASES = tuple(tuple(_terms(phrase) for phrase in group) for group in (
    ("compaction", "compact", "summary", "summaries", "summarization", "context window", "conversation compression"),
    ("retrieval", "lookup", "search", "find", "fetch", "recall", "locate"),
    ("evidence", "citation", "citations", "provenance", "source span", "source spans", "attribution", "quote", "excerpt"),
    ("correction", "corrected", "revision", "revised", "superseded", "replacement"),
    ("admission", "enrollment", "authorization", "permission", "grant", "access control"),
    ("inbox", "dispatch", "delivery", "invalidation notice", "notification", "handoff", "queue", "recipient"),
    ("current", "fresh", "validity", "expiry", "expiration", "outdated"),
    ("restart", "resume", "recover", "recovery", "restore", "checkpoint", "cold start"),
    ("concurrency", "parallelism", "contention", "simultaneous", "locking"),
    ("evaluation", "benchmark", "scoring", "accuracy", "validation", "quality"),
    ("observability", "monitoring", "instrumentation", "tracing", "telemetry", "metrics"),
    ("onboarding", "new joiner", "orientation", "newcomer", "bootstrap", "cold start"),
))


class Refused(ValueError):
    pass


@dataclass(frozen=True)
class Scope:
    tenant: str
    book: str
    generation: str


@dataclass(frozen=True)
class Item:
    id: str
    scope: Scope
    channel: str
    topic: str
    summary: str
    source_ref: str
    available_from: int
    expires_at: int | None

    def reference(self):
        return {"id": self.id, "source_ref": self.source_ref}


@dataclass(frozen=True)
class Consumer:
    consumer: str
    scope: Scope
    channels: frozenset[str]
    need: str
    pull_terms: tuple[str, ...]
    as_of_tick: int
    candidate_limit: int
    feed_limit: int
    feed_byte_budget: int


@dataclass(frozen=True)
class ScoringItem:
    id: str
    topic: str
    summary: str


def raw_json(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha(v):
    return hashlib.sha256(v).hexdigest()


def _pairs(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise Refused("duplicate JSON field")
    return d


def _pinned(path: Path, digest: str, limit: int):
    if type(digest) is not str or not PROOF.fullmatch(digest):
        raise Refused("independent exact file pin required")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        meta = os.fstat(stream.fileno())
        if not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1:
            raise Refused("input must be a standalone regular file")
        raw = stream.read(limit + 1)
    if not 0 < len(raw) <= limit or sha(raw) != digest:
        raise Refused("input bytes or pin not admitted")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs)


def _fields(value, names):
    if type(value) is not dict or set(value) != set(names.split()):
        raise Refused("unexpected object fields")


def _match(v, pattern=ID):
    if type(v) is not str or not pattern.fullmatch(v):
        raise Refused("unsupported identifier")
    return v


def _text(v, n):
    if type(v) is not str or not (0 < len(v.encode("utf-8")) <= n) or not v.strip():
        raise Refused("unsupported description")
    return v


def _int(v, low, high):
    if type(v) is not int or not low <= v <= high:
        raise Refused("integer outside bound")
    return v


def _list(v, max_count, min_count=0):
    if type(v) is not list or not min_count <= len(v) <= max_count:
        raise Refused("list outside bound")
    return v


def _scope(v):
    _fields(v, "tenant book generation")
    return Scope(**{k: _match(t) for k, t in v.items()})


def load_corpus(path: Path, pin: str):
    obj = _pinned(path, pin, 2 * 1024 * 1024)
    _fields(obj, "schema items")
    if obj["schema"] != CORPUS:
        raise Refused("unsupported corpus")
    result, ids = [], set()
    for item in _list(obj["items"], MAX_ITEMS):
        _fields(item, "id scope channel topic summary source_ref available_from expires_at")
        ident = _match(item["id"])
        if ident.casefold() in ids or _match(item["channel"]) not in CHANNELS | {RESERVED}:
            raise Refused("invalid corpus key or channel")
        ids.add(ident.casefold())
        start = _int(item["available_from"], 0, 2**63 - 1)
        end = item["expires_at"]
        if end is not None:
            _int(end, start + 1, 2**63 - 1)
        result.append(Item(ident, _scope(item["scope"]), item["channel"], _text(item["topic"], 256),
                           _text(item["summary"], 1024), _match(item["source_ref"], SOURCE_REF), start, end))
    return tuple(result)


def load_enrollment(path: Path, pin: str, corpus_pin: str):
    _match(corpus_pin, PROOF)
    obj = _pinned(path, pin, 128 * 1024)
    _fields(obj, "schema corpus_sha256 consumers")
    if obj["schema"] != ENROLLMENT or obj["corpus_sha256"] != corpus_pin:
        raise Refused("enrollment does not authorize this exact corpus")
    result, ids = [], set()
    for cfg in _list(obj["consumers"], MAX_CONSUMERS, 1):
        _fields(cfg, "consumer scope channels need pull_terms as_of_tick candidate_limit feed_limit feed_byte_budget")
        ident = _match(cfg["consumer"])
        channels = tuple(_match(ch) for ch in _list(cfg["channels"], len(CHANNELS), 1))
        if ident.casefold() in ids or len(channels) != len(set(channels)) or not set(channels) <= CHANNELS:
            raise Refused("duplicate consumer or unsupported optional channel grant")
        ids.add(ident.casefold())
        candidates = _int(cfg["candidate_limit"], 1, MAX_CANDIDATES)
        result.append(Consumer(
            ident, _scope(cfg["scope"]), frozenset(channels), _text(cfg["need"], 1024),
            tuple(_text(term, 80) for term in _list(cfg["pull_terms"], 16)),
            _int(cfg["as_of_tick"], 0, 2**63 - 1), candidates,
            _int(cfg["feed_limit"], 1, min(MAX_FEED_ITEMS, candidates)),
            _int(cfg["feed_byte_budget"], 2, MAX_FEED_BYTES),
        ))
    return tuple(result)


def eligible(corpus, consumer):
    """Metadata-only exact scope/channel/time check before any scorer is invoked."""
    allowed = CHANNELS & consumer.channels
    return tuple(sorted((item for item in corpus
                         if item.scope == consumer.scope and item.channel in allowed
                         and item.available_from <= consumer.as_of_tick
                         and (item.expires_at is None or consumer.as_of_tick < item.expires_at)),
                        key=lambda item: (-item.available_from, item.id)))


def _concepts(terms):
    windows = set(terms)
    windows = {(term,) for term in windows} | set(zip(terms, terms[1:])) | set(zip(terms, terms[1:], terms[2:]))
    return {idx for idx, aliases in enumerate(ALIASES) if any(a in windows for a in aliases)}


def baseline_score(need: str, candidates: tuple[ScoringItem, ...]):
    """Small exact lexical + grouped-alias proxy, fixed ahead of gold."""
    query = _terms(need)
    words, concepts = set(query) - STOP, _concepts(query)
    tokenized = [(_terms(item.topic) + _terms(item.summary)) for item in candidates]
    common = [(set(tokens) - STOP) & words for tokens in tokenized]
    frequency = Counter(word for shared in common for word in shared)
    return {item.id: sum(min(8, 1 + len(candidates) // (2 * frequency[w])) for w in shared)
            + 4 * len(concepts & _concepts(tokens))
            for item, shared, tokens in zip(candidates, common, tokenized, strict=True)}


def _pack(ordered, consumer):
    refs, size = [], 2  # JSON array delimiters
    for item in ordered:
        if len(refs) >= consumer.feed_limit:
            break
        ref = item.reference()
        with_this = size + len(raw_json(ref)) + bool(refs)
        if with_this <= consumer.feed_byte_budget:
            refs.append(ref)
            size = with_this
    return {"items": refs, "bytes": size, "matched_count": len(ordered)}


def route_pool(pool, consumer, scorer=baseline_score):
    """Use the same scorer/packer on a trusted already-filtered bounded pool."""
    # The scorer cannot receive grants, source paths, reserved notices,
    # other books, later material, or any independently authored labels.
    views = tuple(ScoringItem(item.id, item.topic, item.summary) for item in pool)
    scores = scorer(consumer.need, views)
    ids = {view.id for view in views}
    if (type(scores) is not dict or not set(scores) <= ids
            or any(type(v) is not int or not 0 <= v <= 1_000_000 for v in scores.values())):
        raise Refused("scorer output outside filtered candidate contract")
    wanted = {token for part in consumer.pull_terms for token in _terms(part)}
    found = [item for item, view in zip(pool, views, strict=True)
             if wanted and wanted <= set(_terms(view.topic) + _terms(view.summary))]
    ranked = sorted((item for item in pool if scores.get(item.id, 0) > 0),
                    key=lambda item: (-scores[item.id], -item.available_from, item.id))
    return {"pull": _pack(found, consumer), "broadcast": _pack(pool, consumer),
            "topical": _pack(ranked, consumer)}


def route(corpus, consumers, scorer=baseline_score):
    """The replaceable scorer sees only bounded eligible descriptions and IDs."""
    outcomes, admitted = [], {}
    for consumer in consumers:
        seen = eligible(corpus, consumer)
        pool = seen[:consumer.candidate_limit]
        outcomes.append({"consumer": consumer.consumer, "scope": asdict(consumer.scope),
                         "eligible_count": len(seen), "candidate_count": len(pool),
                         "candidate_truncated": len(seen) - len(pool),
                         "eligible_reference_bytes": len(raw_json([item.reference() for item in seen])),
                         "routes": route_pool(pool, consumer, scorer)})
        admitted[consumer.consumer] = frozenset(item.id for item in seen)
    return outcomes, admitted


def load_gold(admitted, path, expected_sha, corpus_sha, enrollment_sha):
    """Labels are only read after routing. Misses include out-of-cap relevant items."""
    parsed = _pinned(path, expected_sha, 512 * 1024)
    _fields(parsed, "schema corpus_sha256 enrollment_sha256 consumers")
    if (parsed["schema"] != GOLD or parsed["corpus_sha256"] != corpus_sha
            or parsed["enrollment_sha256"] != enrollment_sha):
        raise Refused("gold does not describe the exact enrolled cohort")
    refs = {}
    for row in _list(parsed["consumers"], MAX_CONSUMERS, 1):
        _fields(row, "consumer relevant_ids")
        key = _match(row["consumer"])
        r = tuple(_match(k) for k in _list(row["relevant_ids"], MAX_ITEMS))
        if key not in admitted or key in refs or not set(r) <= admitted[key] or len(r) != len(set(r)):
            raise Refused("gold labels outside consumer visibility or ambiguous")
        refs[key] = frozenset(r)
    if set(refs) != set(admitted):
        raise Refused("one independent label set per enrolled consumer required")
    return refs


def comparison_metrics(selected, truth):
    selected = set(selected)
    return {"true_positives": len(selected & truth), "missed_relevant": len(truth - selected),
            "irrelevant": len(selected - truth), "relevant": len(truth)}


def route_metrics(routes_, truth):
    return {kind: comparison_metrics((x["id"] for x in routes_[kind]["items"]), truth)
            for kind in METHODS}


def annotate(outcomes, admitted, path, expected_sha, corpus_sha, enrollment_sha):
    refs = load_gold(admitted, path, expected_sha, corpus_sha, enrollment_sha)
    for outcome in outcomes:
        outcome["metrics"] = route_metrics(outcome["routes"], refs[outcome["consumer"]])
    return outcomes


def result(status, consumers=()):
    return {"schema": RESULT, "status": status, "consumers": list(consumers),
            "suggestions_only": True, "authorizes_action": False, "sends": 0, "touches_mandatory_lane": False}
