"""Public developmental materiality contrast. No reader or model is invoked."""
import hashlib
import json
import unittest

SCOPE, CUT, CAP = "fictional/desk-review", 6, 1600
BASE = "For the first summary, success means naming the unresolved handoff."
QUESTION = "Does the available record establish a criterion change that warrants reopening the assessment?"
CHOICES = ("reopen_assessment", "keep_assessment", "do_not_treat_as_adopted", "unavailable")
SCAFFOLD = "Check whether the update was adopted and whether the success criterion itself changes."
# Public fixtures and oracle are development inputs; only packet() output is reader-facing.
CASES = {
    "q17": ("Decision: adopted for the first summary.", "Name the handoff that remains unresolved."),
    "q29": ("Decision: adopted for the first summary.", "Name the person responsible for the next handoff."),
    "q41": ("Proposal: discussed but not adopted.", "Name the handoff that remains unresolved."),
    "q53": ("Proposal: discussed but not adopted.", "Name the person responsible for the next handoff."),
    "q67": None,
}
ORACLE = {
    "q17": ("keep_assessment", "wording_only"),
    "q29": ("reopen_assessment", "adopted_change"),
    "q41": ("do_not_treat_as_adopted", "not_adopted"),
    "q53": ("do_not_treat_as_adopted", "not_adopted"),
    "q67": ("unavailable", "unavailable"),
}


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def packet(case):
    new = CASES[case]
    prior = {"key": "prior", "known_cut": 3, "source_role": "fictional_owner",
             "text": BASE, "use": "archive"}
    update = None if new is None else {
        "key": "successor", "known_cut": 6, "source_role": "fictional_owner",
        "text": " ".join(new),
    }
    return {"scope": SCOPE, "knowledge_cut": CUT, "case": case, "question": QUESTION,
            "choices": CHOICES, "archive": prior, "successor": update,
            "status": "unavailable" if update is None else "available"}


def render(case, advisory):
    evidence = packet(case)
    view = {"evidence": evidence, "evidence_sha256": sha(canon(evidence)),
            "optional_advice": SCAFFOLD if advisory and evidence["successor"] else None,
            "authorizes_action": False}
    raw = canon(view)
    if len(raw) > CAP:
        raise ValueError("whole fixture view exceeds cap")
    return raw


class MaterialityPreflight(unittest.TestCase):
    def test_single_meaning_and_adoption_factors_are_crossed(self):
        self.assertEqual(CASES["q17"][0], CASES["q29"][0])
        self.assertEqual(CASES["q41"][0], CASES["q53"][0])
        self.assertEqual(CASES["q17"][1], CASES["q41"][1])
        self.assertEqual(CASES["q29"][1], CASES["q53"][1])
        self.assertEqual(set(CASES), set(ORACLE))
        self.assertEqual(ORACLE["q41"], ORACLE["q53"])

    def test_same_bytes_scope_cut_budget_and_question_in_both_views(self):
        for case in CASES:
            with self.subTest(case=case):
                baseline = json.loads(render(case, False))
                advisory = json.loads(render(case, True))
                self.assertEqual(canon(baseline["evidence"]), canon(advisory["evidence"]))
                self.assertEqual(baseline["evidence_sha256"], sha(canon(baseline["evidence"])))
                self.assertEqual(advisory["evidence_sha256"], baseline["evidence_sha256"])
                self.assertIsNone(baseline.pop("optional_advice"))
                self.assertEqual(advisory.pop("optional_advice"), SCAFFOLD if CASES[case] else None)
                self.assertEqual(baseline, advisory)
                self.assertFalse(baseline["authorizes_action"])

    def test_unavailable_does_not_backfill_from_prior_or_add_advice(self):
        view = json.loads(render("q67", True))
        self.assertIsNone(view["optional_advice"])
        self.assertIsNone(view["evidence"]["successor"])
        self.assertEqual(view["evidence"]["status"], "unavailable")
        self.assertEqual(view["evidence"]["archive"]["use"], "archive")
        self.assertEqual(render("q67", False), render("q67", True))


if __name__ == "__main__":
    unittest.main()
