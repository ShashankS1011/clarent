import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from clarent_bowtie import analyze, BowtieError

class MethodTests(unittest.TestCase):
 def test_example(self):
  import json
  data=json.loads((Path(__file__).resolve().parents[1]/"examples"/"bowtie.json").read_text())
  self.assertTrue(analyze(data))
 def test_rejects_bad_input(self):
  with self.assertRaises(BowtieError): analyze({})

 def test_reports_unguarded_single_and_shared_dependencies(self):
  result=analyze({"top_event":"event","threats":[{"id":"T1"},{"id":"T2"}],"consequences":[{"id":"C1"}],"barriers":[{"id":"B1","side":"preventive","paths":["T1"],"owner":"ops","check":"drill","dependencies":["runner"]},{"id":"B2","side":"preventive","paths":["T1"],"owner":"sec","check":"audit","dependencies":["runner"]}]})
  self.assertEqual([x["id"] for x in result["unguarded"]],["T2","C1"])
  self.assertEqual([x["id"] for x in result["single_barrier"]],["T1"])
  self.assertEqual(result["shared_dependencies"][0]["dependency"],"runner")
 def test_rejects_barrier_without_owner_or_check(self):
  with self.assertRaisesRegex(BowtieError,"owner"):
   analyze({"top_event":"event","threats":[{"id":"T1"}],"consequences":[],"barriers":[{"id":"B1","side":"preventive","paths":["T1"],"check":"test"}]})

if __name__=="__main__": unittest.main()
