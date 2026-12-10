"""Standalone synthetic discriminator, not an enabled adapter or a #11 change."""
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import unittest


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


@dataclass(frozen=True)
class Request:
    scope: str
    review: str
    claim: str
    effective_tick: int
    knowledge_cut: int
    required: tuple[str, ...]


@dataclass(frozen=True)
class Occurrence:
    source: str
    revision: str
    source_digest: str
    start: int
    end: int
    span_digest: str


def resolve(packet, transport_pin, expected, enrolled, complete_sources):
    """Only in-memory, typed synthetic inputs. Return status and exact bytes or None."""
    if type(packet) is not dict or set(packet) != {"request", "occurrences"}:
        return "rejected", None
    if type(packet["request"]) is not dict or type(packet["occurrences"]) is not dict:
        return "rejected", None
    raw = wire(packet)
    if len(raw) > 16_384 or digest(raw) != transport_pin:
        return "rejected", None
    if wire(packet["request"]) != wire(vars(expected)) or set(enrolled) != set(expected.required):
        return "rejected", None
    offered = packet["occurrences"]
    if set(offered) != set(expected.required):
        return "rejected", None
    for key, spec in enrolled.items():
        got = offered[key]
        if type(got) is not dict or set(got) != set(vars(spec)) | {"quote"}:
            return "rejected", None
        if any(type(got.get(field)) is not type(value) or got[field] != value
               for field, value in vars(spec).items()):
            return "rejected", None
    for key, spec in enrolled.items():
        source = complete_sources.get((spec.source, spec.revision))
        if (not isinstance(source, bytes) or len(source) > 16_384
                or digest(source) != spec.source_digest):
            return "unavailable", None
        if not 0 <= spec.start < spec.end <= len(source):
            return "rejected", None
        excerpt = source[spec.start:spec.end]
        try:
            literal = excerpt.decode("utf-8")
        except UnicodeError:
            return "rejected", None
        if literal != offered[key].get("quote") or digest(excerpt) != spec.span_digest:
            return "rejected", None
    return "verified", raw


class OccurrenceDiscriminator(unittest.TestCase):
    def setUp(self):
        self.quote = "Café: 15".encode()
        self.body = "資料\n".encode() + self.quote + b"\nintended:\n" + self.quote
        self.start = self.body.rindex(self.quote)
        self.spec = Occurrence("fixture/charter", "r2", digest(self.body),
                               self.start, self.start + len(self.quote), digest(self.quote))
        self.request = Request("fictional/review", "review-7", "root", 46, 5, ("root",))
        self.enrolled = {"root": self.spec}
        self.packet = {"request": vars(self.request).copy(),
                       "occurrences": {"root": {**vars(self.spec), "quote": self.quote.decode()}}}
        self.sources = {(self.spec.source, self.spec.revision): self.body}

    def run_case(self, packet, sources=None, enrolled=None, pin=None):
        return resolve(packet, pin or digest(wire(packet)), self.request,
                       self.enrolled if enrolled is None else enrolled,
                       self.sources if sources is None else sources)

    def test_exact_second_occurrence_preserves_wire_bytes(self):
        self.assertEqual(self.run_case(self.packet), ("verified", wire(self.packet)))

    def test_same_literal_earlier_at_new_transport_pin(self):
        altered = deepcopy(self.packet)
        first = self.body.index(self.quote)
        self.assertNotEqual(first, self.start)
        self.assertEqual(self.body[first:first+len(self.quote)], self.quote)
        altered["occurrences"]["root"].update(start=first, end=first + len(self.quote))
        self.assertEqual(self.run_case(altered), ("rejected", None))

    def test_same_body_different_source_or_revision(self):
        for field, alternate in (("source", "fixture/copy"), ("revision", "r1")):
            with self.subTest(field=field):
                altered = deepcopy(self.packet)
                altered["occurrences"]["root"][field] = alternate
                row = altered["occurrences"]["root"]
                sources = {**self.sources, (row["source"], row["revision"]): self.body}
                self.assertEqual(self.run_case(altered, sources), ("rejected", None))

    def test_scope_review_effective_tick_and_knowledge_cut(self):
        for field, alternate in (("scope", "fictional/other"), ("review", "review-8"),
                                 ("effective_tick", 42), ("knowledge_cut", 4)):
            with self.subTest(field=field):
                altered = deepcopy(self.packet)
                altered["request"][field] = alternate
                self.assertEqual(self.run_case(altered), ("rejected", None))

    def test_required_descriptor_or_offer_is_missing(self):
        self.assertEqual(self.run_case(self.packet, enrolled={}), ("rejected", None))
        altered = deepcopy(self.packet)
        altered["occurrences"].clear()
        self.assertEqual(self.run_case(altered), ("rejected", None))

    def test_unavailable_original_is_not_verified_or_unchanged(self):
        self.assertEqual(self.run_case(self.packet, {}), ("unavailable", None))
        corrupt = {(self.spec.source, self.spec.revision): self.body + b"!"}
        self.assertEqual(self.run_case(self.packet, corrupt), ("unavailable", None))

    def test_does_not_pass_through_unknown_fields_or_untyped_request(self):
        for kind in ("missing", "extra", "nested", "float"):
            with self.subTest(kind=kind):
                altered = deepcopy(self.packet)
                if kind == "missing":
                    altered.pop("request")
                elif kind == "extra":
                    altered["advice"] = "not evidence"
                elif kind == "nested":
                    altered["occurrences"]["root"]["authorizes_action"] = True
                else:
                    altered["request"]["knowledge_cut"] = 5.0
                self.assertEqual(self.run_case(altered), ("rejected", None))

    def test_transport_pin_independent_of_enrolled_occurrence(self):
        self.assertEqual(self.run_case(self.packet, pin="0" * 64), ("rejected", None))


if __name__ == "__main__":
    unittest.main()
