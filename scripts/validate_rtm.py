"""Validate structural invariants only, not product implementation or semantic approval."""
from pathlib import Path
import json, unittest, collections, csv
D=Path(__file__).resolve().parents[1]/'data'
def read(n):return json.loads((D/(n+'.json')).read_text(encoding='utf-8'))
G={n:read(n) for n in ['requirements','use_cases','stories','api_operations','screens','tables','tests','security_controls','enablers','rules','tasks']}
E=read('edges'); S=read('summary'); nodes={x['id']:x for g in G.values() for x in g}; out=collections.defaultdict(list); incoming=collections.defaultdict(list)
for e in E:out[e['from']].append(e);incoming[e['to']].append(e)
class RTM(unittest.TestCase):
 def test_counts(self):self.assertEqual([len(x) for x in G.values()],[17,40,44,97,38,47,232,26,10,33,36])
 def test_unique_nodes(self):self.assertEqual(len(nodes),sum(map(len,G.values())))
 def test_edges(self):self.assertEqual(len(E),len({(e['from'],e['to'],e['relation']) for e in E}));self.assertTrue(all(e['from'] in nodes and e['to'] in nodes and e['source'] for e in E))
 def test_requirements(self):
  for r in G['requirements']:
   self.assertTrue({'described_by','planned_by'} <= {e['relation'] for e in out[r['id']]})
 def test_stories(self):
  for r in G['stories']:
   self.assertTrue(any(e['relation']=='planned_by' for e in incoming[r['id']]))
   self.assertTrue(any(e['relation']=='realized_by' for e in incoming[r['id']]))
   if r['scope']=='1.0':self.assertTrue({'uses_api','presented_in','verified_by','uses_table'} <= {e['relation'] for e in out[r['id']]})
 def test_use_cases(self):
  for r in G['use_cases']:self.assertTrue(any(e['relation']=='realized_by' for e in out[r['id']]))
 def test_api(self):
  self.assertEqual(97,len({a['operation'] for a in G['api_operations']}))
  for a in G['api_operations']:
   if a['operation'].startswith('GET /health/'):self.assertFalse(any(e['relation']=='calls_api' for e in incoming[a['id']]))
   else:self.assertTrue(any(e['relation']=='calls_api' for e in incoming[a['id']]))
   self.assertTrue(any(e['relation']=='uses_api' for e in incoming[a['id']]))
 def test_scope(self):
  self.assertEqual(40,sum(r['scope']=='1.0' for r in G['stories']))
  for n in G['stories']:
   if n['scope']=='2.0':self.assertFalse(any(e['relation'] in ['uses_api','presented_in','uses_table'] for e in out[n['id']]))
  self.assertFalse(any(nodes[e['from']].get('scope')=='2.0' and nodes[e['to']].get('scope')=='1.0' for e in E))
 def test_test_catalog(self):
  self.assertEqual(123,sum(r['id'].startswith(('MM-T','DB-T','UCS-T','QA-T','API-T','SEC-T')) for r in G['tests']))
  self.assertEqual(231,sum(r['scope']=='1.0' for r in G['tests']))
  self.assertTrue(all(r['execution']=='NOT_RUN_PRODUCT' and incoming[r['id']] for r in G['tests']))
 def test_reverse(self):
  rev={x['id']:x for x in read('reverse_index')};self.assertEqual(set(rev),set(nodes))
  for id,r in rev.items():self.assertEqual(r['incoming'],sorted({e['from'] for e in incoming[id]}));self.assertEqual(r['outgoing'],sorted({e['to'] for e in out[id]}))
 def test_status_provenance(self):self.assertEqual(S['edges'],len(E));self.assertEqual(S['documented_or_context_edges'],sum(e['status']!='CANDIDATE' for e in E));self.assertFalse(S['srs_original_available']);self.assertEqual(S['product_verified_count'],0)
 def test_csv_parity(self):
  for n,g in G.items():
   with (D/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:self.assertEqual([r['id'] for r in csv.DictReader(f)],[r['id'] for r in g])
 def test_rules_controls(self):
  for r in G['rules']+G['security_controls']:self.assertTrue(any(e['relation']=='verified_by' for e in out[r['id']]))
 def test_no_unlinked(self):self.assertEqual(read('unlinked_artifacts'),[])
if __name__=='__main__':unittest.main(verbosity=2)
