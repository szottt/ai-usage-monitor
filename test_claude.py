import unittest, datetime as dt
from collect_claude import parse,BR
class Usage(unittest.TestCase):
    now=dt.datetime(2030,1,1,13,30,tzinfo=BR)
    sample='Current session 25% used Resets 3:00pm (America/Sao_Paulo) Current week (all models) 50% used Resets Jan 5, 2030, 5am (America/Sao_Paulo)'
    def test_real_format(self):
        a,b=parse(self.sample,self.now)
        self.assertEqual((a['remaining'],b['remaining']),(75,50))
        self.assertEqual((a['reset'],b['reset']),(dt.datetime(2030,1,1,15,tzinfo=BR).timestamp(),dt.datetime(2030,1,5,5,tzinfo=BR).timestamp()))
    def test_invalid(self):
        for x in ('',self.sample[:55],self.sample.replace('25%','101%'),self.sample.replace('3:00pm','3:00am')):
            with self.assertRaises(ValueError): parse(x,self.now)
