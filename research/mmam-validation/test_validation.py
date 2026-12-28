import unittest
from analyze_validation import aiken,agreement,bootstrap,expert,paired,DIMS
class Test(unittest.TestCase):
 def test_aiken(self):self.assertAlmostEqual(aiken([4,4,3,4,3,4,4,3])['v'],.875)
 def test_bounds(self):
  self.assertEqual(aiken([1]*8)['v'],0);self.assertEqual(aiken([4]*8)['v'],1)
 def test_invalid(self):
  with self.assertRaises(ValueError):aiken([0,4])
 def test_exact(self):self.assertEqual(agreement([(0,0),(5,5)])['kappa_linear'],1)
 def test_degenerate(self):self.assertIsNone(agreement([(2,2)]*3)['kappa_linear'])
 def test_disagree(self):self.assertEqual(agreement([(0,5),(5,0)])['kappa_linear'],-1)
 def test_no_pairs(self):self.assertIsNone(agreement([])['mae'])
 def test_bootstrap(self):self.assertIsNone(bootstrap({'a':[(1,2)]})['ci95'])
 def test_missing_expert(self):
  r=dict(instrument_version='0.1.0',instrument_sha256='a'*64,round_id='R1',rubric_id='X',expert_id='E1',critical_issue='NO',comment='',**{d:'4' for d in DIMS})
  self.assertEqual(expert([r],8)['results']['X']['dimensions']['relevance']['screen'],'REVIEW')
 def test_state_exclusion(self):
  r=dict(instrument_version='0.1.0',instrument_sha256='a'*64,round_id='R1',unit_id='U1',cluster_id='C1',subcategory_code='X',sample_type='VIGNETTE',evaluator_a='A',evaluator_b='B',state_a='PENDING',state_b='SCORED',score_a='',score_b='0')
  self.assertEqual(paired([r])['numeric']['n'],0);self.assertEqual(paired([r])['state_agreement'],0)
if __name__=='__main__':unittest.main()
