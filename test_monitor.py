import unittest, tempfile, pathlib, os, json, time
import monitor as m
class Tests(unittest.TestCase):
    def test_claude(self):
        rows=m.claude({"rate_limits":{"five_hour":{"used_percentage":33,"resets_at":1900000000}},"transcript_path":"SECRET"})
        self.assertEqual(rows,[{"label":"5 horas","remaining":67,"reset":1900000000}])
    def test_codex(self):
        self.assertEqual(m.codex({"rateLimits":{"primary":{"usedPercent":40,"windowDurationMins":300,"resetsAt":1900000000},"secondary":None}})[0]["remaining"],60)
    def test_missing(self):
        self.assertEqual(m.claude({}),[]);self.assertEqual(m.codex({}),[])
    def test_invalid(self):
        for v in (-1,101,float("nan"),True,"23"):
            with self.assertRaises(ValueError): m.percent(v)
    def test_persist(self):
        with tempfile.TemporaryDirectory() as temp:
            prev=m.DATA
            try:
                m.DATA=pathlib.Path(temp)
                m.save("claude",[m.window("Teste",80)],"Teste")
                self.assertEqual(m.state()["providers"][0]["windows"][0]["remaining"],80)
                self.assertEqual(len(list(m.DATA.glob("*.jsonl"))),1)
                self.assertEqual((m.DATA/"claude.json").stat().st_mode&0o777,0o600)
            finally:m.DATA=prev
if __name__=="__main__": unittest.main()
