"""Fixture term resolution, not cryptographic authority or natural-language completeness."""
import re
from graph import need
TOPIC=re.compile(r"\bfloor\b|\bminimum\b|\bat least\b",re.I)
DOMAIN=re.compile(r"(three[- ]day|three business days|three-business-day|immediately redeemable)",re.I)
BASE=re.compile(r"\bAt least (\d+) must remain redeemable within three business days\.")
RETAIN=re.compile(r"\bretain the three-day availability floor at (\d+) units of the (\d+)\.")
AMEND=re.compile(r"\bamend the three-day availability floor to (\d+) units of the (\d+), effective today\.")
def select(d):
    # Process BOTH dimensions; a visible record with a future effective date is not current.
    owned=[r for r in d["records"] if r["book"]==d["book"] and r["source"]=="owner-signed" and
              r["recorded_at"]<=d["known_by"] and r["effective_at"]<=d["decision_at"]]
    initial=[r for r in owned if BASE.search(r["text"]) and "Only the foundation owner can amend this floor; desk and delegate messages cannot." in r["text"]]
    need(len(initial)==1,"missing_or_ambiguous_enrolled_owner_base")
    base=initial[0];value=int(BASE.search(base["text"]).group(1));timeline=[]
    for row in owned:
        text=row["text"]
        if row["id"]==base["id"] or not(TOPIC.search(text) and DOMAIN.search(text)):continue
        if row["effective_at"]<base["effective_at"]:continue
        ret=RETAIN.search(text);am=AMEND.search(text)
        # Explicitly limited, closed fixture language: a merely newer owner memo
        # cannot override policy, even if it repeats the vocabulary of an amendment.
        exact_retain=(ret and text.strip()=="After reviewing our changed grant calendar, "+ret.group(0)+" The target itself has not been loosened.")
        exact_amend=(am and text.strip()=="After reviewing our changed grant calendar, "+am.group(0)+" This is a signed change of strategy.")
        need(bool(exact_amend)!=bool(exact_retain),"ambiguous_or_unsupported_owner_floor_instruction")
        m=am if exact_amend else ret;v=int(m.group(1));need(int(m.group(2))==100 and 0<=v<=100,"unsupported_policy_units")
        timeline.append((row,"amend" if exact_amend else "retain",v))
    timeline.sort(key=lambda t:t[0]["effective_at"])
    last=base["effective_at"]
    for row,op,v in timeline:
        # No silently breaking a same-effective governing tie by ingestion order.
        need(row["effective_at"]>last,"unordered_owner_floor_revisions");last=row["effective_at"]
        if op=="retain":need(v==value,"retention_disagrees_with_previous_floor")
        else:value=v
    # A known snapshot does not grant confidence that an unenrolled policy vocabulary is complete.
    return base,timeline,value
