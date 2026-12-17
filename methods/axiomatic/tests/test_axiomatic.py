import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from clarent_axiomatic import analyze, DesignError

class MethodTests(unittest.TestCase):
 def test_example(self):
  import json
  data=json.loads((Path(__file__).resolve().parents[1]/"examples"/"axiomatic.json").read_text())
  self.assertTrue(analyze(data))
 def test_rejects_bad_input(self):
  with self.assertRaises(DesignError): analyze({})
if __name__=="__main__": unittest.main()
