"""Supplement: dual held examples and one-sided populations, without inferred global coverage."""
import json
from check import A,B,rows,check
cases = {
    "both_rows":check(rows,{
        "held_true":(f"Order {B} for SYN is held for review.","ok","supported",[B]),
        "sibling_not_held":(f"Order {A} for SYN is held for review.","revise","contradicted",[A])}),
    "only_filled_row":check(rows[:1],{"all":("All SYN orders filled.","unverified","unverified",[])}),
    "only_held_row":check(rows[1:],{"any":("At least one SYN order filled.","unverified","unverified",[])})}
print(json.dumps(cases,indent=2))
raise SystemExit(int(any(r["differences"] for group in cases.values() for r in group.values())))
