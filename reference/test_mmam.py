import unittest, random
from fractions import Fraction as F
from dataclasses import replace
from mmam import *

def u(i,score=None,**kw):
    return Unit(f'GV.OC-{i:02}',True,kw.pop('state','SCORED' if score is not None else 'PENDING'),score,**kw)
def run(*rows): return calculate(rows,[x.code for x in rows])['global']
class TestMMAM(unittest.TestCase):
 def test_MM_T01(self): self.assertEqual(run(u(1,2),u(2,3),u(3,4))['mmi'],3)
 def test_MM_T02(self):
    r=run(u(1,0),u(2,4),u(3),u(4,state='NA_APPROVED'));self.assertEqual((r['mmi'],r['aci']),(2,F(200,3)))
 def test_MM_T03(self):
    r=run(u(1));self.assertEqual((r['mmi'],r['aci'],r['evi']),(None,0,None))
 def test_MM_T04(self):
    r=run(u(1,state='NA_APPROVED'));self.assertEqual((r['mmi'],r['aci']),(None,None))
 def test_MM_T05(self):
    r=run(u(1,0),u(2,state='NA_REQUESTED'));self.assertEqual((r['mmi'],r['aci']),(0,50))
 def test_MM_T06(self):
    for n in [-1,6,True,2.0,'2']:
     with self.subTest(n=n),self.assertRaises(ValueError):run(u(1,n))
 def test_MM_T07(self): self.assertEqual(unit_gap(u(1,2,target_score=4,target_approved=True,importance=3))['gpi'],6)
 def test_MM_T08(self): self.assertEqual(unit_gap(u(1,5,target_score=4,target_approved=True))['gap'],0)
 def test_MM_T09(self): self.assertIsNone(unit_gap(u(1,target_score=4,target_approved=True))['gap'])
 def test_MM_T10(self): self.assertEqual(run(u(1,5,target_score=4,target_approved=True),u(2,1,target_score=4,target_approved=True))['mgi'],F(3,2))
 def test_MM_T11(self): self.assertEqual(run(u(1,5),*[Unit(f'ID.AM-{i:02}',True,'SCORED',0) for i in range(1,4)])['mmi'],F(5,4))
 def test_MM_T13(self): self.assertEqual((classify(F(39999,10000)),decimal2(F(39999,10000))),('ADVANCED','4.00'))
 def test_evi_zero(self): self.assertEqual(run(u(1,0,backed=True),u(2,5))['evi'],50)
 def test_evi_independent(self): self.assertEqual(run(u(1,3,backed=True))['mmi'],run(u(1,3))['mmi'])
 def test_out_of_scope(self): self.assertEqual(run(u(1,4),replace(u(2,0),in_scope=False))['mmi'],4)
 def test_duplicate(self):
    with self.assertRaises(ValueError):run(u(1,1),u(1,2))
 def test_missing_unit(self):
    with self.assertRaises(ValueError):calculate([u(1,1)],['GV.OC-01','GV.OC-02'])
 def test_invalid_weight(self):
    with self.assertRaises(ValueError):run(u(1,1,weight=2))
 def test_invalid_state_score(self):
    with self.assertRaises(ValueError):run(u(1,2,state='PENDING'))
 def test_target_draft(self): self.assertIsNone(run(u(1,2,target_score=4))['mgi'])
 def test_importance_unknown(self): self.assertIsNone(unit_gap(u(1,2,target_score=4,target_approved=True))['gpi'])
 def test_suggest_gap(self): self.assertEqual(suggest(['MET','NOT_MET','MET','UNKNOWN','UNKNOWN'])['score'],1)
 def test_suggest_unknown(self): self.assertEqual(suggest(['MET','MET','UNKNOWN','MET','UNKNOWN']),{'score':None,'lower_bound':2,'reason':'NEXT_LEVEL_UNKNOWN'})
 def test_suggest_zero(self): self.assertEqual(suggest(['NOT_MET']+['UNKNOWN']*4,absence_confirmed=True)['score'],0)
 def test_suggest_no_zero(self): self.assertIsNone(suggest(['NOT_MET']+['UNKNOWN']*4)['score'])
 def test_suggest_conflict(self): self.assertEqual(suggest(['NOT_MET','MET']+['UNKNOWN']*3,absence_confirmed=True)['reason'],'CONFLICT')
 def test_suggest_five(self): self.assertEqual(suggest(['MET']*5)['score'],5)
 def test_closure(self):
    rows=[u(1,0,backed=True,target_score=4,target_approved=True,importance=3)]; self.assertEqual(mathematical_blockers(rows,[rows[0].code]),[])
 def test_closure_no_data(self): self.assertIn('NO_SCORED_UNITS',mathematical_blockers([],[]))
 def test_closure_missing_importance(self):
    x=u(1,1,backed=True,target_score=3,target_approved=True);self.assertIn('MISSING_IMPORTANCE',mathematical_blockers([x],[x.code]))
 def test_evolution(self): self.assertEqual(evolution(F(2),F(3),compatibility_verified=True),1)
 def test_incomparable(self): self.assertIsNone(evolution(F(2),F(3),compatibility_verified=False))
 def test_round(self): self.assertEqual([decimal2(F(1,200)),decimal2(F(-1,200)),decimal2(F(2,3))],['0.01','-0.01','0.67'])
 def test_classification_edges(self): self.assertEqual([classify(F(i)) for i in range(6)],['VERY_LOW','LOW','INTERMEDIATE','ADVANCED','HIGH','HIGH'])
 def test_properties(self):
    rng=random.Random(72)
    for _ in range(250):
     rows=[u(i,rng.randrange(6),backed=bool(rng.randrange(2)),target_score=rng.randrange(6),target_approved=True,importance=rng.randrange(1,4)) for i in range(1,11)]
     a=run(*rows); rng.shuffle(rows);self.assertEqual(a,run(*rows));self.assertEqual(sum(a['distribution']),a['counts']['scored_count']); self.assertTrue(0<=a['mmi']<=5 and 0<=a['mgi']<=5 and 0<=a['evi']<=100); self.assertEqual(a['mmp'],a['mmi']*20)
     first=rows[0];higher=replace(first,score=min(5,first.score+1));b=run(higher,*rows[1:]);self.assertGreaterEqual(b['mmi'],a['mmi']);self.assertLessEqual(b['mgi'],a['mgi'])
if __name__=='__main__':unittest.main()
