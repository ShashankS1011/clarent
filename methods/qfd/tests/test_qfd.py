import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from clarent_qfd import analyze, QFDError

class MethodTests(unittest.TestCase):
 def test_example(self):
  import json
  data=json.loads((Path(__file__).resolve().parents[1]/"examples"/"qfd.json").read_text())
  self.assertTrue(analyze(data))
 def test_rejects_bad_input(self):
  with self.assertRaises(QFDError): analyze({})

 def test_ranks_weighted_requirements_and_flags_empty_rows(self):
  result=analyze({"needs":[{"id":"N1","weight":5},{"id":"N2","weight":2}],"technical_requirements":[{"id":"R1"},{"id":"R2"}],"relationships":[{"need":"N1","requirement":"R1","value":9,"reason":"direct"},{"need":"N2","requirement":"R2","value":3,"reason":"indirect"}]})
  self.assertEqual(result["ranking"][0]["id"],"R1")
  self.assertEqual(result["empty_needs"],[])
  self.assertAlmostEqual(sum(result["relative_importance"].values()),1.0)
 def test_rejects_relationship_without_reason(self):
  with self.assertRaisesRegex(QFDError,"requires a reason"):
   analyze({"needs":[{"id":"N","weight":1}],"technical_requirements":[{"id":"R"}],"relationships":[{"need":"N","requirement":"R","value":9}]})

if __name__=="__main__": unittest.main()
