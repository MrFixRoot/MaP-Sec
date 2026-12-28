import unittest
from dataclasses import replace
from recommendations import *
H='a'*64
C=Context('org-demo','rev-demo',H,'0.1.0','0.1.0')
U=Unit('ID.AM-02',True,'SCORED',2,True,4,True,3,H)
V=Unit('GV.PO-01',True,'SCORED',1,True,3,True,2,H)
R=Rule(U.code,3,'Completar inventario','Complete inventory',('SYN-C3',))
S=Rule(V.code,2,'Formalizar política','Formalize policy',('SYN-C2',))
def run(u=U,rules=(R,)): return generate(C,[u],rules)
class Tests(unittest.TestCase):
 def test_next(self):
    p=run()['proposals'][0];self.assertEqual((p['next_level'],p['gap'],p['gpi'],p['base_priority']),(3,2,6,'MEDIUM'))
 def test_zero(self): self.assertEqual(run(replace(U,score=0),[replace(R,next_level=1)])['proposals'][0]['next_level'],1)
 def test_at_target(self): self.assertEqual(run(replace(U,score=4))['proposals'],[])
 def test_above_target(self): self.assertEqual(run(replace(U,score=5))['proposals'],[])
 def test_pending(self): self.assertEqual(run(replace(U,state='PENDING',score=None,backed=False))['diagnostics'][0]['reason'],'ASSESSMENT_PENDING')
 def test_na_requested(self): self.assertFalse(run(replace(U,state='NA_REQUESTED',score=None,backed=False))['proposals'])
 def test_na_approved(self): self.assertFalse(run(replace(U,state='NA_APPROVED',score=None,backed=False,target_approved=False))['proposals'])
 def test_outside(self): self.assertFalse(run(replace(U,in_scope=False,backed=False,target_approved=False))['proposals'])
 def test_draft_target(self): self.assertEqual(run(replace(U,target_approved=False))['diagnostics'][0]['reason'],'TARGET_PENDING')
 def test_missing_rule(self): self.assertEqual(run(rules=[])['diagnostics'][0]['reason'],'MISSING_RULE')
 def test_unbacked(self): self.assertTrue(run(replace(U,backed=False))['proposals'][0]['provisional'])
 def test_unknown_importance(self): self.assertIsNone(run(replace(U,importance=None))['proposals'][0]['gpi'])
 def test_strict_score(self):
    with self.assertRaises(ValueError):run(replace(U,score=True))
 def test_duplicate_rule(self):
    with self.assertRaises(ValueError):run(rules=[R,R])
 def test_duplicate_unit(self):
    with self.assertRaises(ValueError):generate(C,[U,U],[R])
 def test_missing_translation(self):
    with self.assertRaises(ValueError):run(rules=[replace(R,action_en=' ')])
 def test_missing_criteria(self):
    with self.assertRaises(ValueError):run(rules=[replace(R,criterion_ids=())])
 def test_dependencies(self):
    r=replace(R,dependencies=((V.code,2),));p=generate(C,[U,V],[r,S])['proposals'][0];self.assertEqual(p['dependencies'][0]['status'],'UNMET')
 def test_dependency_unknown(self):
    r=replace(R,dependencies=((V.code,2),));p=generate(C,[U,replace(V,backed=False)],[r,S])['proposals'][0];self.assertEqual(p['dependencies'][0]['status'],'UNVERIFIED')
 def test_order(self): self.assertEqual(generate(C,[U,V],[R,S]),generate(C,[V,U],[S,R]))
 def test_order_unknown_last(self): self.assertEqual(generate(C,[replace(U,importance=None),V],[R,S])['proposals'][0]['code'],V.code)
 def test_stable_key(self):
    a=run()['proposals'][0];b=run(replace(U,target=5))['proposals'][0];self.assertEqual(a['key'],b['key']);self.assertNotEqual(a['basis_hash'],b['basis_hash'])
 def test_tenant_key(self): self.assertNotEqual(run()['proposals'][0]['key'],generate(replace(C,organization_id='other'),[U],[R])['proposals'][0]['key'])
 def test_reconcile(self):
    a=run()['proposals'];b=run(replace(U,basis_hash='b'*64))['proposals'];self.assertEqual([reconcile(x,y)[0]['operation'] for x,y in [([],a),(a,a),(a,b),(a,[])]],['CREATE','KEEP','REVIEW_REQUIRED','SUPERSEDE'])
 def test_override(self): self.assertEqual(elevate('MEDIUM','HIGH','Obligación documentada'),'HIGH')
 def test_override_reject(self):
    for base,target,reason in [('HIGH','LOW','x'),('LOW','HIGH',''),(None,'HIGH','x')]:
     with self.assertRaises(ValueError):elevate(base,target,reason)
if __name__=='__main__':unittest.main()
