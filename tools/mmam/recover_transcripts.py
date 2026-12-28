import json, re, csv, hashlib
from pathlib import Path
from collections import Counter
import argparse
a=argparse.ArgumentParser();a.add_argument('--source',required=True,type=Path);a.add_argument('--output',required=True,type=Path);args=a.parse_args();P=args.output;D=args.source;P.mkdir(parents=True,exist_ok=False)
def dump(name,o): (P/name).write_text(json.dumps(o,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
cats={'GV.OC':range(1,6),'GV.RM':range(1,8),'GV.RR':range(1,5),'GV.PO':range(1,3),'GV.OV':range(1,4),'GV.SC':range(1,11),'ID.AM':[1,2,3,4,5,7,8],'ID.RA':range(1,11),'ID.IM':range(1,5),'PR.AA':range(1,7),'PR.AT':[1,2],'PR.DS':[1,2,10,11],'PR.PS':range(1,7),'PR.IR':range(1,5),'DE.CM':[1,2,3,6,9],'DE.AE':[2,3,4,6,7,8],'RS.MA':range(1,6),'RS.AN':[3,6,7,8],'RS.CO':[2,3],'RS.MI':[1,2],'RC.RP':range(1,7),'RC.CO':[3,4]}
codes=[f'{c}-{n:02}' for c,ns in cats.items() for n in ns]; assert len(codes)==106 and len(set(codes))==106
cal={f'GV.OC-{i:02}' for i in range(1,6)}|{'ID.AM-01','PR.AA-03','DE.CM-01','RS.MA-01','RC.RP-03'}
batches=['CALIBRATION-01','GOVERN-02','IDENTIFY-03','PROTECT-04','DETECT-05','RESPOND-06','RECOVER-07']; fn=dict(zip(['GV','ID','PR','DE','RS','RC'],batches[1:]))
expected={c: batches[0] if c in cal else fn[c[:2]] for c in codes};assert list(Counter(expected.values()).values())==[10,26,20,21,10,12,7]
dump('expected-csf2-catalog.json',{'source':'https://doi.org/10.6028/NIST.CSWP.29','framework_version':'2.0','subcategories':[{'subcategory_code':c,'category_code':c.split('-')[0],'function_code':c[:2],'batch':expected[c]} for c in codes]})
# Recover only exact text from explicit rows, not fabricated completions.
records={c:{'subcategory_code':c,'expected_batch':expected[c],'levels_es':{},'source_mentions':[]} for c in codes}; sources=[]
for f in sorted(D.rglob('*.txt'), key=lambda f: (f.read_text(encoding='utf-8').splitlines()[0] if f.stat().st_size else '', str(f))):
 lines=f.read_text(encoding='utf-8').splitlines();
 if not lines:continue
 heading=lines[0]; m=re.match(r'# (03\.1(?:\.\d)?) —',heading)
 if not m:continue
 doc=m[1]; sources.append({'document':doc,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'title':heading[2:]});
 for c in codes:
  if re.search(r'(?<![A-Z0-9])'+re.escape(c)+r'(?!\d)', '\n'.join(lines)):records[c]['source_mentions'].append(doc)
 def add(c,n,criterion,evidence,line):
  if c not in records:return
  val={'criterion':criterion,'evidence':evidence,'document':doc,'line':line}
  old=records[c]['levels_es'].get(str(n))
  if not old: records[c]['levels_es'][str(n)]=val
  elif old['criterion']!=criterion: records[c].setdefault('alternative_rows',[]).append({'level':n,**val})
 current=None; table=False; matrix=[]; summary=False
 for i,l in enumerate(lines,1):
  if l.startswith('#'):
   h=re.search(r'Rúbrica(?: \d+)?[^\n]*?((?:GV|ID|PR|DE|RS|RC)\.[A-Z]{2}-\d{2})',l)
   if h: current=h[1]
   elif re.match(r'^#{1,3} ',l):current=None
   table=False; matrix=[];summary=False
  if l.startswith('| Nivel |'):
   cells=[x.strip() for x in l.strip('|').split('|')]; matrix=cells[1:] if all(c in records for c in cells[1:]) else []
   table='Criterio' in l and 'Evidencia' in l;summary=False
  elif l.startswith('| Código | Nivel 3'):
   summary=True; table=False;matrix=[]
  elif l.startswith('|'):
   cells=[x.strip() for x in l.strip('|').split('|')]
   if cells[0] in list('012345'):
    n=int(cells[0]);
    if table and current and len(cells)==3:add(current,n,cells[1],cells[2],i)
    if matrix and len(cells)==len(matrix)+1:
     for c,criterion in zip(matrix,cells[1:]):add(c,n,criterion,None,i)
   elif summary and cells[0] in records and len(cells)==3:add(cells[0],3,cells[1],cells[2],i)
  elif l.strip():table=False;matrix=[];summary=False
  # Summary arrays in GOVERN and IDENTIFY, without treating them as original JSON.
  if doc in ('03.1.1','03.1.2'):
   for mm in re.finditer(r'id:"([A-Z]{2}\.[A-Z]{2}-\d{2})".*?l:(\[.*?\]),e:(\[.*?\])',l):
    c=mm[1]; lv=json.loads(mm[2]);ev=json.loads(mm[3]); assert len(lv)==len(ev)==6
    for n,(a,b) in enumerate(zip(lv,ev)):add(c,n,a,b,i)
  # Calibration five exact arrays embedded in the transcript
  if doc=='03.1' and l.startswith('{@body const examples='):
   for mm in re.finditer(r'id:"([A-Z]{2}\.[A-Z]{2}-\d{2})".*?levels:(\[.*?\]),ev:(\[.*?\])',l):
    c=mm[1]; lv=json.loads(mm[2]);ev=json.loads(mm[3]); assert len(lv)==len(ev)==6
    for n,(a,b) in enumerate(zip(lv,ev)):add(c,n,a,b,i)
# ensure no misattributed rows by inspection of counts
rows=[]
for c,r in records.items():
 lv=r['levels_es']; count=len(lv); evidence=sum(bool(v['evidence']) for v in lv.values());r['status']='SIX_LEVELS_AND_EVIDENCE_ES' if count==evidence==6 else 'PARTIAL_ES' if count else 'MENTION_ONLY' if r['source_mentions'] else 'NOT_LOCATED';rows.append({'subcategory_code':c,'function_code':c[:2],'category_code':c.split('-')[0],'expected_batch':expected[c],'original_json':'NOT_AVAILABLE','document_status':r['status'],'levels_es':count,'evidence_es':evidence,'source_documents':';'.join(sorted(r['source_mentions']))})
with (P/'coverage-matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
dump('transcript-recovery-partial.json',{'status':'PARTIAL_TRANSCRIPT_RECOVERY','publishable':False,'importable':False,'warning':'Spanish excerpts only; not original bilingual rubrics. No inferred fields. References are physical source text line numbers.','sources':sorted(sources,key=lambda x:x['document']),'records':list(records.values())})
print('coverage',Counter(r['document_status'] for r in rows),'levels',sum(r['levels_es'] for r in rows),'evidence',sum(r['evidence_es'] for r in rows))
print('missing or partial',[(r['subcategory_code'],r['levels_es']) for r in rows if r['levels_es']!=6]); print('alternatives',[(c,len(r.get('alternative_rows',[]))) for c,r in records.items() if r.get('alternative_rows')])
# common structural schema, compatible with described last batches, stricter checks separately
S={'type':'string','minLength':1,'pattern':r'\S'};C=lambda v:{'const':v};I=lambda a,b:{'type':'integer','minimum':a,'maximum':b}
def O(p):return {'type':'object','required':list(p),'properties':p,'additionalProperties':False}
def A(i,n=1,m=None):return {'type':'array','minItems':n,'items':i,**({'maxItems':m} if m is not None else {})}
B=O({'es':S,'en':S}); crit=O({'id':S,'required':{'type':'boolean'},'text':B});level=O({'level':I(0,5),'criteria':A(crit),'expected_evidence':A(B),'sufficiency':B});prompt=O({'id':S,'scored':C(False),'text':B}); rule=O({'id':S,'next_level':I(1,5),'condition':O({'state':C('SCORED'),'current_score':I(0,4),'target_score_gt_current':C(True)}),'action':B,'closure_criterion_ids':{**A(S),'uniqueItems':True},'expected_evidence':A(B),'requires_human_review':C(True)})
common={'document_id':C('MAP-SEC-AIS-001'),'instrument_version':C('0.1.0'),'methodology_version':C('0.1.0'),'framework_version':C('2.0'),'status':C('DRAFT'),'publishable':C(False),'expected_total':C(106)}
props={'rubric_id':{'type':'string','pattern':r'^MMAM-(GV|ID|PR|DE|RS|RC)\.[A-Z]{2}-\d{2}-01$'},'subcategory_code':{'enum':codes},'function_code':{'enum':['GV','ID','PR','DE','RS','RC']},'category_code':{'enum':list(cats)},'title':B,'outcome':B,'question':B,'prompts':A(prompt,2),'applicability':B,'weight':C(1),'levels':A(level,6,6),'recommendation_rules':A(rule,5,5),'references':A(O({'framework':C('NIST CSF 2.0'),'subcategory_code':S,'url':{'type':'string','format':'uri'}})),'review_status':C('DRAFT')}
for name,root in [('mmam-batch.schema.json',O({**common,'batch':{'enum':batches},'rubrics':A(O(props),1,106)})),('mmam-instrument.schema.json',O({**common,'rubrics':A(O(props),106,106)}))]:dump(name,{'$schema':'https://json-schema.org/draft/2020-12/schema','title':'MMAM v0.1.0 candidate exchange contract',**root})
