"""Synthetic fixtures only; no methodological content or production seed."""
import copy, json, tempfile, unittest
from pathlib import Path
from consolidate_instrument import BATCHES,NAMES,consolidate,encode
from validate_instrument import catalog,validate,load

T={'es':'Dato sintético de prueba.','en':'Synthetic test data.'}
def fixture(c):
    rid='MMAM-'+c+'-01'
    levels=[{'level':n,'criteria':[{'id':f'{rid}-L{n}-C01','required':True,'text':T}],'expected_evidence':[T],'sufficiency':T} for n in range(6)]
    return {'rubric_id':rid,'subcategory_code':c,'function_code':c[:2],'category_code':c.split('-')[0],'title':T,'outcome':T,'question':T,'prompts':[{'id':f'{rid}-P{i:02}','scored':False,'text':T} for i in (1,2)],'applicability':T,'weight':1,'levels':levels,'recommendation_rules':[{'id':f'REC-{c}-L{n}','next_level':n,'condition':{'state':'SCORED','current_score':n-1,'target_score_gt_current':True},'action':T,'closure_criterion_ids':[levels[n]['criteria'][0]['id']],'expected_evidence':[T],'requires_human_review':True} for n in range(1,6)],'references':[{'framework':'NIST CSF 2.0','subcategory_code':c,'url':'https://doi.org/10.6028/NIST.CSWP.29'}],'review_status':'DRAFT'}
def obj(batch=None):
    o={'document_id':'MAP-SEC-AIS-001','instrument_version':'0.1.0','methodology_version':'0.1.0','framework_version':'2.0','status':'DRAFT','publishable':False,'expected_total':106,'rubrics':[fixture(c) for c,r in catalog().items() if not batch or r['batch']==batch]}
    if batch:o['batch']=batch
    return o
class Tests(unittest.TestCase):
    def test_valid(self):self.assertEqual(validate(obj()),[])
    def test_duplicate_same_count(self):
        o=obj();o['rubrics'][-1]=o['rubrics'][0];self.assertTrue(any('DUPLICATE_CODE' in x for x in validate(o)))
    def test_hierarchy(self):
        o=obj();o['rubrics'][0]['function_code']='RC';self.assertTrue(any('HIERARCHY' in x for x in validate(o)))
    def test_levels(self):
        o=obj();o['rubrics'][0]['levels'][2]['level']=1;self.assertTrue(any('LEVEL_SEQUENCE' in x for x in validate(o)))
    def test_closure(self):
        o=obj();o['rubrics'][0]['recommendation_rules'][0]['closure_criterion_ids']=['fake'];self.assertTrue(any('CLOSURE_REFERENCES' in x for x in validate(o)))
    def test_transition(self):
        o=obj();o['rubrics'][0]['recommendation_rules'][0]['condition']['current_score']=4;self.assertTrue(any('RULE_TRANSITION' in x for x in validate(o)))
    def test_language(self):
        o=obj();o['rubrics'][0]['title']={'es':'Texto','en':'   '};self.assertTrue(any('SCHEMA' in x for x in validate(o)))
    def test_publishable(self):
        o=obj();o['publishable']=True;self.assertTrue(validate(o))
    def test_wrong_batch(self):
        o=obj('GOVERN-02');o['rubrics'][0]=fixture('RC.RP-01');self.assertTrue(any('UNEXPECTED_CODES' in x for x in validate(o,True)))
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.json';p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):load(p)
    def test_pipeline_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=consolidate(p,p/'out');self.assertEqual(r['status'],'BLOCKED');self.assertFalse((p/'out'/'mmam-csf2-instrument-v0.1.0.json').exists())
    def test_pipeline_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src=p/'in';src.mkdir()
            for b in BATCHES:(src/NAMES[b]).write_bytes(encode(obj(b)))
            for name in ('a','b'):self.assertEqual(consolidate(src,p/name)['status'],'PASS')
            for name in ('mmam-csf2-instrument-v0.1.0.json','instrument-manifest.json','instrument-validation-report.json'):
                self.assertEqual((p/'a'/name).read_bytes(),(p/'b'/name).read_bytes())
    def test_pipeline_invalid_batch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);src=p/'in';src.mkdir()
            for b in BATCHES:(src/NAMES[b]).write_bytes(encode(obj(b)))
            b='RECOVER-07';o=obj(b);o['rubrics'][0]['weight']=2;(src/NAMES[b]).write_bytes(encode(o))
            self.assertEqual(consolidate(src,p/'out')['status'],'BLOCKED');self.assertFalse((p/'out'/'instrument-manifest.json').exists())
if __name__=='__main__':unittest.main()
