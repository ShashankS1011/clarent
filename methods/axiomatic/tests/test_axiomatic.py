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

 def test_classifies_diagonal_matrix_as_uncoupled(self):
  result=analyze({"functional_requirements":[{"id":"F1"},{"id":"F2"}],"design_parameters":[{"id":"D1"},{"id":"D2"}],"cells":[{"fr":"F1","dp":"D1","reason":"a"},{"fr":"F2","dp":"D2","reason":"b"}]})
  self.assertEqual(result["classification"],"uncoupled")
 def test_finds_decoupled_order_after_permutation(self):
  result=analyze({"functional_requirements":[{"id":"F1"},{"id":"F2"}],"design_parameters":[{"id":"D1"},{"id":"D2"}],"cells":[{"fr":"F1","dp":"D1","reason":"a"},{"fr":"F1","dp":"D2","reason":"b"},{"fr":"F2","dp":"D2","reason":"c"}]})
  self.assertEqual(result["classification"],"decoupled")
  self.assertEqual(result["dp_order"],["D2","D1"])
 def test_rejects_more_functional_requirements_than_parameters(self):
  with self.assertRaisesRegex(DesignError,"more functional requirements"):
   analyze({"functional_requirements":[{"id":"F1"},{"id":"F2"}],"design_parameters":[{"id":"D1"}],"cells":[]})

if __name__=="__main__": unittest.main()
