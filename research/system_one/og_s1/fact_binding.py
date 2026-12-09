"""Conservative binding of an extracted numeric tuple to one literal source assertion.

This is a finite source grammar, not an entailment model or a verifier of the source itself.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import re
from typing import TYPE_CHECKING

from .world import COMPANY_NAMES, FACT_PHRASES, FACT_SPECS

if TYPE_CHECKING:
    from .extract import Fact

SCHEMA = "og.t24-surface-binding/v1"
FIELDS = ("name", "value", "unit", "period", "entity")
COMPANIES = {**{k:k for k in COMPANY_NAMES}, **{name: ticker for ticker, name in COMPANY_NAMES.items()}}
NAMES = {phrase: name for name, phrase in FACT_PHRASES.items()}
# An unlisted uppercase identifier can be copied literally, never resolved to an external legal entity.
entity_pat = r"(?P<entity>" + "|".join(re.escape(s) for s in sorted(COMPANIES, key=len, reverse=True)) + r"|[A-Z]{2,8})"
metric_pat = r"(?P<metric>" + "|".join(re.escape(s) for s in sorted(NAMES,key=len,reverse=True)) + r")"
number_pat = r"(?P<number>-?(?:0|[1-9][0-9]{0,13})(?:\.[0-9]{1,12})?)"
measure_pat = r"(?P<prefix>\$?)" + number_pat + r"(?P<suffix>%|B|x| ratio)"
# Two native T24 forms with explicit period, plus a simple named-period report form.
# 'Year over year' is *not* in itself a fiscal reporting period; differently scoped prose is unknown.
FORMS = (
    (re.compile(entity_pat + r" reported " + measure_pat + r" gross margin for the quarter\."), "gross_margin","quarterly"),
    (re.compile(r"Annual revenue growth at " + entity_pat + r" came in at " + measure_pat + r"\."), "revenue_growth","annual"),
    (re.compile(entity_pat + r" reported (?P<period>annual|quarterly) " + metric_pat + r" of " + measure_pat + r"\."), None,None),
)


@dataclass(frozen=True)
class Binding:
    status: str
    occurrences: int
    quote_span: tuple[int, int] | None
    number_span: tuple[int, int] | None
    fields: dict[str, str]
    source_fields: dict | None
    reason: str

    def as_dict(self):
        return {"status": self.status, "literal_occurrences": self.occurrences, "quote_span": self.quote_span,
                "number_span": self.number_span, "field_support": self.fields, "source_fields": self.source_fields,
                "reason": self.reason}


def _whole_sentence(text, start, end):
    # Refuse a quote clipped from indirect/negated/conditional text in the same sentence, including a wrapped line.
    return ((start == 0 or (text[start-1].isspace() and (not text[:start].strip() or text[:start].rstrip()[-1] in ".!?")))
            and (end == len(text) or text[end].isspace()))


def _read_assertion(quote):
    for form, name, period in FORMS:
        m = form.fullmatch(quote)
        if not m:
            continue
        g = m.groupdict()
        name = name or NAMES[g["metric"]]
        period = period or g["period"]
        unit = {("", "%"): "%", ("$", "B"): "$B", ("", "x"): "x", ("", " ratio"): "ratio"}.get((g["prefix"],g["suffix"]))
        if unit != FACT_SPECS[name]["unit"]:
            return None
        return ({"name": name, "value": g["number"], "unit": unit, "period": period,
                 "entity": COMPANIES.get(g["entity"],g["entity"])}, m.span("number"))
    return None


def _field_match(k, candidate, observed):
    if k == "value":
        try:
            if type(candidate) not in (int,float) or not Decimal(str(candidate)).is_finite():
                return "unknown"
            same = Decimal(str(candidate)) == Decimal(observed[k])
        except (ValueError,InvalidOperation):
            return "unknown"
    else:
        if not isinstance(candidate,str) or not candidate:
            return "unknown"
        # Only unit-preserving and identity-preserving spellings are equivalent here. In particular,
        # never turn "$M" into "$B" without conversion or a fiscal year+quarter into a generic period.
        if k == "unit":
            candidate = {"percent":"%","pct":"%","times":"x"}.get(candidate,candidate)
        if k == "entity":
            candidate = COMPANIES.get(candidate,candidate)
        if k == "name":
            candidate = NAMES.get(candidate,candidate)
        same = candidate == observed[k]
    return "matched" if same else "mismatched"


def bind_one(text: str, fact: Fact) -> Binding:
    fields = dict.fromkeys(FIELDS, "unknown")
    quote = fact.quote
    n = text.count(quote) if isinstance(quote, str) and quote.strip() else 0
    if n != 1:
        return Binding("quote_only" if n else "no_literal_quote", n, None, None, fields, None,
                       "repeated quote; occurrence not identified" if n else "no exact nonblank quote")
    a = text.index(quote); b = a + len(quote)
    parsed = _read_assertion(quote) if _whole_sentence(text,a,b) else None
    if parsed is None:
        return Binding("quote_only", n, (a,b), None, fields, None,
                       "not a supported, uniquely scoped whole assertion")
    observed, (u,v) = parsed
    for k in FIELDS:
        checks = [_field_match(k, getattr(fact,k), observed)]
        if fact._submitted is not None:
            checks.append(_field_match(k, fact._submitted.get(k), observed))
        fields[k] = "mismatched" if "mismatched" in checks else "unknown" if "unknown" in checks else "matched"
    if fact._submitted is not None and fact._submitted.get("quote") != quote:
        return Binding("quote_only", n,(a,b),(a+u,a+v),fields,observed,"submitted quote differs from normalized candidate")
    status = ("fields_disagree" if "mismatched" in fields.values() else
              "bound_assertion" if all(s == "matched" for s in fields.values()) else "quote_only")
    reason = {"bound_assertion":"all five fields bound to this literal assertion",
              "fields_disagree":"the submitted tuple differs from the parsed assertion",
              "quote_only":"one or more submitted fields cannot be checked"}[status]
    return Binding(status, n, (a,b), (a+u,a+v), fields, observed, reason)


def bound_projection(text: str, facts):
    """Return T03 schema rows and a non-authoritative admission receipt, without reading external state."""
    from .extract import to_schema_facts
    admitted, findings = [], []
    for fact in facts:
        finding = bind_one(text,fact)
        if finding.status == "bound_assertion":
            admitted.append(fact)
        # Do not emit a pseudo-JSON NaN/Infinity if a malformed typed candidate reaches this boundary.
        candidate = fact.to_dict()
        if type(candidate["value"]) not in (int, float) or not Decimal(str(candidate["value"])).is_finite():
            candidate["value"] = None
        raw = fact._submitted
        submitted = None if raw is None else {
            k: v if (type(v) in (str, int, bool) or type(v) is float and Decimal(str(v)).is_finite()) else None
            for k,v in raw.items() if k in FIELDS}
        findings.append({"candidate": candidate, "submitted_fields_before_normalization": submitted, **finding.as_dict()})
    return to_schema_facts(admitted), {
        "schema": SCHEMA, "document_text_sha256_utf8":sha256(text.encode("utf-8")).hexdigest(),
        "span_unit":"Unicode code points, [start,end)", "submitted":len(findings), "admitted":len(admitted),
        "findings":findings, "scope":"textual assertion only; source authenticity, world truth and action authority are not assessed"}
