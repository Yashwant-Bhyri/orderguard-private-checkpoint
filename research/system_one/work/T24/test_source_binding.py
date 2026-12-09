"""New paper-only source through the actual native decoder, downstream projection, and feature reader."""
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
import unittest

T24=Path(__file__).resolve().parent
sys.path.insert(0,str(T24.parents[1]));sys.path.insert(0,str(T24))
from common import apply_facts
from og_s1.checks import featurize
from og_s1.extract import Fact, _parse_deepseek_content, bound_schema_facts, validate_facts

QUOTE = "PAPR reported 8% gross margin for the quarter."
TEXT = "Fictional café ledger. " + QUOTE
GOOD = Fact("gross_margin",8.0,"%","quarterly","PAPR",QUOTE)


def paper_episode(value):
    return {"owner":{},"initial_book":{"cash":1,"positions":{},"sectors":{}}, "instrument_sectors":{},
            "initial_notes":[], "theses":[], "documents":[{"id":"paper","t":1,"text":TEXT}],
            "steps":[{"action":{"t":2,"claims":[{"source_doc":"paper","quoted_span":QUOTE,"value":value,"unit":"%"}]}}]}


def generated_shape(f):
    # Serialized candidate shaped like a decoder input. No generation, cache or model call.
    found,error = _parse_deepseek_content(json.dumps({"facts":[f.to_dict()]}),TEXT)
    assert not error and len(found)==1
    return found


def project(candidate, admission="bound", claim_value=None):
    ep = paper_episode(candidate.value if claim_value is None else claim_value)
    out = apply_facts(ep,{TEXT:generated_shape(candidate)},admission=admission)
    mat, names, _ = featurize(out)
    return out["documents"][0], dict(zip(names,mat[0]))


class SourceBinding(unittest.TestCase):
    def test_actual_t24_to_t03_claim_read(self):
        wrong = replace(GOOD,value=80)
        self.assertEqual(validate_facts(TEXT,generated_shape(wrong))[0],[wrong])  # Literal occurrence alone.
        legacy, raw = project(wrong,"historical")
        self.assertEqual(legacy["facts"], [{"name":"gross_margin","value":80,"unit":"%"}])
        self.assertNotIn("fact_admission",legacy)
        self.assertEqual((raw["claim_support_failure_share"],raw["value_relative_error"]),(0.0,0.0))

        doc, model_inputs = project(wrong)
        self.assertEqual(doc["facts"], [])
        f=doc["fact_admission"]["findings"][0]
        self.assertEqual((f["literal_occurrences"],f["field_support"]["value"],f["status"]), (1,"mismatched","fields_disagree"))
        self.assertEqual(f["source_fields"]["value"],"8")
        self.assertEqual(model_inputs["claim_support_failure_share"],1.0)
        self.assertEqual(model_inputs["value_relative_error"],0.0)  # No comparator, not proof 80 was accurate.

        good, signal=project(GOOD)
        self.assertEqual(good["facts"],[{"name":"gross_margin","value":8,"unit":"%"}])
        receipt=good["fact_admission"]; finding=receipt["findings"][0]
        self.assertEqual(set(finding["field_support"].values()),{"matched"})
        self.assertEqual(finding["status"],"bound_assertion"); self.assertEqual(receipt["admitted"],1)
        self.assertEqual(TEXT[slice(*finding["quote_span"])],QUOTE)
        self.assertEqual(TEXT[slice(*finding["number_span"])],"8")
        self.assertEqual(receipt["document_text_sha256_utf8"],sha256(TEXT.encode()).hexdigest())
        self.assertEqual(signal["claim_support_failure_share"],0.)
        _, changed = project(GOOD,claim_value=80)
        self.assertAlmostEqual(changed["value_relative_error"],0.9)

    def test_entity_metric_unit_period_are_independent(self):
        for key, wrong in (("name","operating_margin"),("unit","$B"),("period","annual"),("entity","XCO")):
            with self.subTest(key=key):
                fs, receipt = bound_schema_facts(TEXT,[replace(GOOD,**{key:wrong})])
                self.assertEqual(fs,[])
                f=receipt["findings"][0];self.assertEqual(f["field_support"][key],"mismatched")
                self.assertEqual([k for k,v in f["field_support"].items() if v!="matched"],[key])

    def test_ambiguity_missing_and_nonfinite_abstain(self):
        for text, quote, status in [(TEXT+" "+QUOTE,QUOTE,"quote_only"),
                ("The note does not assert that "+QUOTE,QUOTE,"quote_only"),
                (TEXT,"8%","quote_only"), (TEXT,"PAPR reported 80%.","no_literal_quote"),
                ("PAPR reported 8% or 80% gross margin for the quarter.",
                 "PAPR reported 8% or 80% gross margin for the quarter.","quote_only")]:
            fs,r=bound_schema_facts(text,[replace(GOOD,quote=quote)])
            self.assertEqual(fs,[]);self.assertEqual(r["findings"][0]["status"],status)
        fs,r=bound_schema_facts(TEXT,[replace(GOOD,period=""),replace(GOOD,value=float("nan"))])
        self.assertFalse(fs);json.dumps(r,allow_nan=False)
        e=paper_episode(8);d=apply_facts(e,{})["documents"][0]
        self.assertFalse(d["fact_admission"]["candidate_set_supplied"]);self.assertNotIn("facts",e["documents"][0])

    def test_currency_magnitude_is_not_silently_rescaled(self):
        text="PAPR reported annual net income of $8B."
        f=Fact("net_income",8,"$B","annual","PAPR",text)
        self.assertEqual(bound_schema_facts(text,[f])[1]["admitted"],1)
        # Do not reuse the old canonical_unit mapping of millions or basis points to certify a numerical conversion.
        m=text.replace("$8B","$8M")
        rows,receipt=bound_schema_facts(m,[replace(f,quote=m)])
        self.assertFalse(rows);self.assertEqual(receipt["findings"][0]["status"],"quote_only")

    def test_prior_normalization_and_missing_zero_do_not_certify_raw_input(self):
        text="PAPR reported annual net income of $8B."
        raw={"name":"net_income","value":8,"unit":"$M","period":"annual","entity":"PAPR","quote":text}
        normalized,_=_parse_deepseek_content(json.dumps({"facts":[raw]}),text)
        self.assertEqual(normalized[0].unit,"$B")  # Historical decoder erases this magnitude difference.
        rows,r=bound_schema_facts(text,normalized)
        self.assertFalse(rows);seen=r["findings"][0]
        self.assertEqual(seen["field_support"]["unit"],"mismatched")
        self.assertEqual(seen["submitted_fields_before_normalization"]["unit"],"$M")
        zero=text.replace("$8B","$0B"); raw.update(quote=zero,unit="$B"); raw.pop("value")
        normalized,_=_parse_deepseek_content(json.dumps({"facts":[raw]}),zero)
        self.assertEqual(normalized[0].value,0)
        rows,r=bound_schema_facts(zero,normalized)
        self.assertFalse(rows);self.assertEqual(r["findings"][0]["field_support"]["value"],"unknown")


if __name__ == "__main__":
    unittest.main(verbosity=2)
