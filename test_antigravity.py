import unittest
from collect_antigravity import parse

class TestUsage(unittest.TestCase):
    def test_remaining(self):
        a,b=parse(dict(status="SUCCESS",response="Gemini Models\tWeekly Limit Remaining\t80%\t2030-01-02T00:00:00Z\nClaude and GPT models\tFive Hour Limit Remaining\t100%\t"))
        self.assertEqual(a["remaining"],80)
        self.assertTrue(a["reset"])
        self.assertIsNone(b["reset"])
    def test_reject(self):
        for pct in ["101%","-1%","NaN%","0.7"]:
            with self.assertRaises(ValueError):
                parse(dict(status="SUCCESS",response="Gemini Models\tWeekly Limit Remaining\t"+pct+"\t"))
