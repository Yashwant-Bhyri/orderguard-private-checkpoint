import unittest
from read import witness, shadow

class Tests(unittest.TestCase):
    def test_read_only_native_contract(self):
        clear, grounded, uncited, unsure = witness()["cases"]
        self.assertIsNone(clear["native_look_check"]["return"])
        self.assertIsNone(clear["native_look_check"]["exception"])
        self.assertEqual(grounded["native_look_check"], uncited["native_look_check"])
        self.assertEqual(grounded["separate_shadow_read"]["source_exposures"], ["source_content_shown"])
        self.assertEqual(uncited["separate_shadow_read"]["source_list"], "empty")
        self.assertEqual(unsure["native_look_check"]["exception"], "RuntimeError")

    def test_only_exact_no_objection(self):
        for s in ["go?", "go on hold", ["go"], "go\nno", "stop:", "stop: why\nlater", None]:
            self.assertEqual(shadow({"answer":s})["outcome"], "unclear_review")
        for s in ["go","Go"," GO "]:
            self.assertEqual(shadow({"answer":s})["outcome"], "no_hold_suggested")
        self.assertEqual(shadow({"answer":"stop: needs review"})["outcome"], "hold_suggested")

if __name__ == "__main__": unittest.main()
