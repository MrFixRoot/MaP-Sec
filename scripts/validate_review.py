from pathlib import Path
import unittest,json,sys,csv
from fractions import Fraction
from reference_checks import canon,fingerprint,display,classification,metrics,gap_priority
P=Path(__file__).resolve().parents[1]
def read(p):return json.loads((P/p).read_text())
A=read('review/decisions.json');F=read('review/finding-disposition.json');G=read('review/gates.json');D=read('contracts/domain-baseline.json'); IDS={a['id'] for a in A}
class Review(unittest.TestCase):
 def test_decisions(self):
  self.assertEqual(len(A),20);self.assertEqual(len(IDS),20)
  for a in A:
   self.assertEqual(a['status'],'PROPOSED');self.assertTrue(all(a[k] for k in ['context','decision','alternatives','consequences','acceptance','source']))
   self.assertTrue((P/'docs/adr'/f"{a['id'].lower()}.md").is_file())
 def test_findings(self):
  self.assertEqual({f['id'] for f in F},{f'RTM-F{i:02}' for i in range(1,18)})
  for f in F:
   self.assertFalse(f['closed']);self.assertTrue(f['adr_ids']);self.assertTrue(set(f['adr_ids'])<=IDS)
   self.assertEqual(set(f['adr_ids']),{a['id'] for a in A if f['id'] in a['findings']})
 def test_gates(self):
  self.assertEqual(len(G),4);self.assertEqual(set(x for g in G for x in g['requires']),IDS)
  self.assertTrue(all(g['state'] in ('BLOCKED','PENDING_APPROVAL') for g in G))
 def test_csv(self):
  with (P/'review/decisions.csv').open(encoding='utf-8-sig') as f:self.assertEqual([r['id'] for r in csv.DictReader(f)],[r['id'] for r in A])
 def test_lifecycle(self):
  states=set(D['enums']['revision']); self.assertTrue(all(t['from'] in states and t['to'] in states for t in D['transitions']))
  self.assertEqual([t['from'] for t in D['transitions'] if t['command']=='finalize'],['UNDER_REVIEW']); self.assertFalse(D['rectification']['mutates_original'])
  self.assertTrue(all(not (set(s)&{'COMPLETED','ARCHIVED'}) for s in D['writes_by_state'].values()))
 def test_scope(self):
  self.assertEqual(D['scope']['tables_reference']+len(D['scope']['candidate_new_tables']),48);self.assertEqual(len(D['scope']['deferred']),10)
  self.assertEqual(D['enums']['criterion'],['MET','NOT_MET','UNKNOWN'])
 def test_priority_bands(self):
  values=[(n,p) for p,(a,b) in D['priority_bands'].items() for n in range(a,b+1)];self.assertEqual(sorted(n for n,p in values),list(range(16)))
  self.assertEqual(gap_priority(2,4,3),(2,6,'MEDIUM'));self.assertEqual(gap_priority(5,3,3),(0,0,'NONE'));self.assertEqual(gap_priority(2,4,None),(2,None,None))
 def test_rounding(self):
  self.assertEqual(display(Fraction(3995,1000)),'4.00'); self.assertEqual(classification(Fraction(3995,1000)),'ADVANCED');self.assertEqual(display(Fraction(-1,8)),'-0.13');self.assertIsNone(display(None))
 def test_canon(self):
  self.assertEqual(canon({'z':1,'a':'e\u0301'}),b'{"a":"\xc3\xa9","z":1}')
  self.assertEqual(fingerprint('evidence',{'z':1,'a':'e\u0301'}),fingerprint('evidence',{'a':'é','z':1})); self.assertNotEqual(fingerprint('evidence',{'a':1}),fingerprint('recommendation',{'a':1}));self.assertNotEqual(fingerprint('evidence',{'a':1}),fingerprint('evidence',{'a':2}))
 def test_canon_invalid(self):
  for invalid in ({'x':1.2},{'é':1,'e\u0301':2}):
   with self.assertRaises(ValueError):canon(invalid)
 def test_metrics(self):
  def r(score,state,backed,target,approved,scope=True):return dict(score=score,state=state,backed=backed,target=target,target_approved=approved,scope=scope)
  rows=[r(0,'SCORED',True,2,True),r(4,'SCORED',False,3,True),r(None,'PENDING',False,None,False),r(None,'NA_APPROVED',False,None,False),r(5,'SCORED',True,5,True,False)]
  self.assertEqual(metrics(rows),dict(MMI=Fraction(2),MMP=Fraction(40),ACI=Fraction(200,3),EVI=Fraction(50),MGI=Fraction(1)))
  self.assertEqual(metrics([]),dict(MMI=None,MMP=None,ACI=None,EVI=None,MGI=None))
  self.assertEqual(metrics([r(None,'NA_REQUESTED',False,None,False)])['ACI'],0)
if __name__=='__main__':unittest.main(verbosity=2)
