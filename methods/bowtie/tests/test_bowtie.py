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
if __name__=="__main__": unittest.main()
