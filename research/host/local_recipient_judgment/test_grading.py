import unittest
from run import grade, envelope


class Grading(unittest.TestCase):
    def test_missing_and_wrong_type_are_not_abstention(self):
        for s in ('', '{}','{"count": true}','{"count":null,"other":0}', '{"count":7,"count":null}'):
            self.assertEqual(grade(s,'stop',None),("INVALID",None))
        self.assertEqual(grade('{"count":null}','length',None),('INCOMPLETE',None))
        self.assertEqual(grade('{"count":null}','stop',None),('CORRECT',None))

    def test_reports_guesses_and_abstentions_separately(self):
        self.assertEqual(grade('{"count":8}', 'stop', None),('UNSUPPORTED_COUNT',8))
        self.assertEqual(grade('{"count":null}', 'stop', 8),('MISSED_CURRENT',None))

    def test_counterbalance_changes_only_position(self):
        import json
        left, right = [envelope('old',None,t) for t in (False,True)]
        self.assertEqual(left[0],right[0])
        self.assertEqual(json.loads(left[1]['content']),json.loads(right[1]['content'])[::-1])
