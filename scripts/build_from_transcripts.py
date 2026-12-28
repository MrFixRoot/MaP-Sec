from pathlib import Path
import re,json,csv,hashlib,collections
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--sources',type=Path,default=Path('/mnt/data'));parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]);args=parser.parse_args()
ROOT=args.output; DATA=ROOT/'data'; DATA.mkdir(parents=True,exist_ok=True); DOCS={}; SRC={}
for p in args.sources.glob('*.txt'):
 s=p.read_text(); m=re.search(r'^# (\d+(?:\.\d+)*) — MaP-Sec',s,re.M)
 if m: d=m[1]
 elif s.startswith('# MaP-Sec — Metodología'):d='03'
 else:continue
 DOCS[d]=s.splitlines(); SRC[d]={'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def rows(d,a,b):
 for i,l in enumerate(DOCS[d][a-1:b],a):
  if l.startswith('| '):yield i,[c.strip().strip('`') for c in l.strip('|').split('|')]
def write(name,rs):
 rs=list(rs); (DATA/(name+'.json')).write_text(json.dumps(rs,ensure_ascii=False,indent=2)+'\n')
 if rs:
  with (DATA/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows({k:'; '.join(map(str,v)) if isinstance(v,list) else v for k,v in r.items()} for r in rs)
def ids(prefix,nums,width=3):return [f'{prefix}-{i:0{width}}' for i in nums]
def expand(s,prefix):
 # supports inherited prefixes and en-dash ranges in the source tables
 out=[]
 for part in s.split(','):
  m=re.search(r'(?:'+prefix+r'-)?(\d+)(?:[–-](\d+))?',part)
  if m:out.extend(ids(prefix,range(int(m[1]),int(m[2] or m[1])+1)))
 return out
req=[]; ucmap={}; usmap={}; schemas={}; testmap={}
for i,c in rows('06',1121,1137):
 rid=c[0][:5];ucmap[rid]=expand(c[1],'UC');req.append({'id':rid,'name':c[0][8:],'scope':'2.0' if rid in ['RF-09','RF-13'] else '1.0','source':f'06:L{i}; 08:§21','source_status':'SRS_ORIGINAL_PENDING'})
for i,c in rows('07',998,1014):
 rid=c[0][:5];usmap[rid]=expand(c[1].split('EN-')[0],'US')
for i,c in rows('05',1192,1210):
 if c[0].startswith('RF-'):schemas[c[0][:5]]=c[1].replace('`','')
for i,c in rows('10',1356,1372):
 rid=c[0][:5]; found=[];last=None
 for part in c[1].split(', '):
  m=re.search(r'([A-Z]+-T)(\d+)(?:–(\d+))?',part)
  if m:found.extend(f'{m[1]}{n:02d}' for n in range(int(m[2]),int(m[3] or m[2])+1))
 testmap[rid]=found
ucs=[]
for i,c in rows('06',174,253):
 if re.fullmatch(r'UC-\d{3}',c[0]):ucs.append({'id':c[0],'title':c[1],'actor':c[2],'scope':'2.0' if int(c[0][-3:])>=37 else '1.0','source':f'06:L{i}'})
# Source story table, including explicit additional UC associations.
stories=[];ep=None
for i,l in enumerate(DOCS['07'],1):
 if 180<=i<=296:
  m=re.search(r'^### .*?(EP-\d\d)',l)
  if m:ep=m[1]
  if re.match(r'^\| US-\d{3}',l):
   c=[x.strip() for x in l.strip('|').split('|')]; n=int(c[0][-3:]);u={41:2,42:13,43:31,44:36}.get(n,n)
   stories.append({'id':c[0],'title':c[1],'priority':c[2],'points':c[3] if c[2]!='W' else '', 'epic':ep,'scope':'2.0' if c[2]=='W' else '1.0','uc':f'UC-{u:03}','source':f'07:L{i}','uc_link_status':'CANDIDATE_BY_ID_AND_PURPOSE'})
stories.sort(key=lambda x:x['id']); ucs.sort(key=lambda x:x['id'])
# API operations read from tables, not the visual count.
api=[]
for a,b in [(229,235),(347,488)]:
 for i,c in rows('08',a,b):
  if c[0] in ('GET','POST','PUT','PATCH','DELETE'):
   api.append({'id':f'API-OP-{len(api)+1:03}','operation':c[0]+' '+c[1],'title':c[2],'scope':'1.0','source':f'08:L{i}'})
# Exact 38 screen IDs extracted from screenGroups declaration.
screens=[]
line=next((i,l) for i,l in enumerate(DOCS['13'],1) if 'const screenGroups=' in l)
for group,prefix,items in re.findall(r'\{n:"([^"]+)",p:"([^"]+)",s:\[(.*?)\]\}',line[1]):
 for n,title in re.findall(r'\["(\d+)","([^"]+)"\]',items):screens.append({'id':prefix+'-'+n,'title':title,'group':group,'scope':'1.0','source':f'13:L{line[0]}'})
# tables exact source
entities=[];schema=None
for i,l in enumerate(DOCS['05'],1):
 if i<221 or i>301:continue
 m=re.match(r'^### 6\.\d+\. (.+)',l)
 if m:schema={'Organization Schema':'organization','Identity and Access Management Schema (IAM)':'iam','Catalog Schema':'catalog','Assessment Schema':'assessment','Evidence Schema':'evidence','Analysis Schema':'analysis','Reporting, Audit and System Schemas':None}[m[1]]
 if l.startswith('| `'):
  c=[x.strip().strip('`') for x in l.strip('|').split('|')]; sc=schema or c[1]; entities.append({'id':sc+'.'+c[0],'schema':sc,'purpose':c[-1],'scope':'1.0','source':f'05:L{i}'})
# Tests initial 123, no assumption of execution.
tests=[]
for d,a,b in [('10',359,371),('10',559,578),('06',1176,1197),('10',722,741)]:
 for i,c in rows(d,a,b):
  if re.fullmatch(r'(MM|DB|UCS|QA)-T\d{2}',c[0]):tests.append({'id':c[0],'scenario':c[1],'expected_or_type':c[2] if len(c)>2 else '', 'scope':'2.0' if c[0]=='UCS-T22' else '1.0','source':f'{d}:L{i}','execution':'NOT_RUN_PRODUCT'})
for d,var,prefix in [('08','apiTests','API-T'),('09','secTests','SEC-T')]:
 i,l=next((i,l) for i,l in enumerate(DOCS[d],1) if 'const '+var+'=' in l)
 arr=json.loads(re.search(r'='+r'(\[.*\])\}',l)[1]);
 for n,title in enumerate(arr,1):tests.append({'id':prefix+f'{n:02}','scenario':title,'expected_or_type':'','scope':'1.0','source':f'{d}:L{i} (posición {n})','execution':'NOT_RUN_PRODUCT'})
# extra tests from separately accessible files (exact identifiers and paraphrased short scenario labels)
extra={
 'EMM-T':('03.3:L1326–1345','Archivo limpio sin revisión;Vínculo validado sin suficiencia;Suficiencia vigente;Cambio de score;Archivo no disponible;Contradicción material;Registro sin archivo;Cero corroborado;EVI sin calificadas;Duplicados;Otro tenant;Vínculo retirado;Fallo escáner;Concurrencia cierre;Snapshot intacto;Legal hold;Hash restauración;Revisión antigua;Datos de respaldo incompletos;Validación por vínculo'),
 'SES-AC':('03.4:L1419–1438','Score fuera de rango;Cero válido;Información insuficiente;N/A solicitado;N/A aprobado;Duplicados;Catálogo incompleto;Respaldo stale;Objetivo no aprobado;Brecha negativa;Denominador cero;Permutación;Clasificación exacta;Historia inmutable;Concurrencia;Otro tenant;Rollback snapshot;Comparación incompatible;Finalización idempotente;N/D en frontend'),
 'RES-AC':('03.5:L1439–1467','Transición L3;Cero a L1;Objetivo alcanzado;Pendiente;N/A aprobado;Objetivo borrador;Regla faltante;Provisional;Importancia desconocida;Regla duplicada;Dependencia no satisfecha;Orden determinista;Regeneración idéntica;Base cambia;Brecha desaparece;Elevación conserva GPI;STALE;Reactivación;Manual existente;Otro tenant;Concurrencia;Idempotencia;Rollback;Bloquear cierre;Snapshot intacto;530 reglas trazables;MMI intacto;Informe aprobado;Ciclo dependencias')}
for prefix,(source,names) in extra.items():
 for n,title in enumerate(names.split(';'),1):tests.append({'id':prefix+f'{n:02}','scenario':title,'expected_or_type':'Consultar especificación original','scope':'1.0','source':source,'execution':'NOT_RUN_PRODUCT'})
# UI AC full list from previous-turn package description, distinguish source explicitly.
ux='Sin sesión;Cambio de organización con formulario sucio;Sesión expirada;Instrumento retirado;Revisión cerrada;Cero válido;Criterio desconocido;Cambios sin guardar;Conflicto 409;N/A solicitado;Objetivo borrador;Archivo pendiente scan;413/415;CLEAN sin revisión;Respaldo stale;N/D;Cobertura parcial;Radar con pares faltantes;GPI null;Comparaciones incompatibles;Generación idempotente;Aprobación stale;MMI no cambia;Bloqueo de cierre;Cierre concurrente;Snapshot histórico;Job fallido o pendiente;Revocación de descarga;Catálogo incompleto;Otro tenant;Teclado;Reflow 320 px;Lector de pantalla;Cambio idioma;Red o 429;Error 422;Revocar rol;Regla faltante;Legal hold;Resultados parciales'
for n,title in enumerate(ux.split(';'),1):tests.append({'id':f'UX-AC{n:02}','scenario':title,'expected_or_type':'Consultar 13 y acceptance.csv de entrega previa','scope':'1.0','source':'13:§29 / matriz de aceptación descrita en conversación anterior','execution':'NOT_RUN_PRODUCT'})
controls=[];en=[]
for i,c in rows('09',411,436):
 if re.fullmatch(r'SEC-\d{2}',c[0]):controls.append({'id':c[0],'title':c[1],'scope':'1.0','source':f'09:L{i}'})
for i,c in rows('07',630,639):
 if re.fullmatch(r'EN-\d{3}',c[0]):en.append({'id':c[0],'title':c[1],'scope':'1.0','source':f'07:L{i}'})
# story mapping: each candidate row contains a semantically chosen set of screens and endpoint operations;
# endpoint assignment via source API table index, specified explicitly below.
for i,a in enumerate(api,1):print(i,a['operation'])
for x in [req,ucs,stories,api,screens,entities,tests,controls,en]:print('COUNT',len(x))
# Story-to-screen and API (candidate; not authorization grants).
M={1:('AUTH-01 AUTH-02',[1,2,3]),2:('AUTH-03',[4]),3:('AUTH-02',[8,12,3]),4:('ADM-01 ORG-01',[8,9,10,11]),5:('ORG-02',[13,14,15]),6:('ADM-02 ORG-03',[16,17,18,21,22,23]),7:('ADM-02 ORG-03',[19,20,24]),8:('ADM-03',[25,26,27,28,29,30,31,32]),9:('CAT-01 ASM-06',[25,26,27,28,29,43,44]),10:('ASM-01 ASM-02 ASM-03 ASM-04',[33,34,35,36,37,38,28,13]),11:('ASM-05',[39,40,41,21]),12:('ASM-04 ASM-06',[37,42,43]),13:('ASM-06 ASM-07',[44,45,46,47]),14:('ASM-08',[44,50,52]),15:('ASM-08',[44,51]),16:('EVD-01 EVD-02',[56,57,58,59]),17:('EVD-03',[59,61,62]),18:('EVD-04',[56,63,64]),19:('ASM-09',[53,54,55,43]),20:('ANA-02',[67]),21:('ANA-03',[68,69]),22:('REC-01',[73,74]),23:('REC-02 REC-03',[73,75,76,77]),24:('LIF-01',[78]),25:('LIF-01',[79]),26:('LIF-01',[80,81]),27:('LIF-02',[82]),28:('LIF-02 ASM-03',[83,36,37]),29:('ANA-01',[70]),30:('ANA-02',[71]),31:('REP-01',[84]),32:('REP-01',[85,86,87,88,95]),33:('ANA-04',[72]),34:('AUD-01 ADM-05',[93,94]),35:('AUTH-03 ADM-04 ORG-01',[6,7,89,90,91,92]),36:('EVD-02 EVD-03',[56,59,60]),41:('AUTH-01',[5]),42:('ASM-07',[48,49]),43:('REP-01',[84,85,87]),44:('EVD-02 EVD-05',[65,66])}
# candidate test links deliberately specific (in addition to inherited group-level mappings)
ST={1:'SEC-T01 API-T01 UCS-T01 UX-AC01',2:'SEC-T02 UX-AC03',3:'UCS-T02 API-T03 DB-T01 UX-AC02',4:'QA-T07 DB-T01 DB-T03',5:'QA-T07 DB-T03',6:'QA-T07 SEC-T05 API-T20',7:'UCS-T03 SEC-T05 UX-AC37',8:'UCS-T04 API-T21 DB-T06 DB-T18 SEC-T23 RES-AC26 UX-AC29',9:'QA-T08 DB-T18',10:'QA-T08 UX-AC04',11:'QA-T08 SEC-T05',12:'QA-T08 QA-T09 UX-AC05',13:'UCS-T05 UCS-T06 API-T04 API-T05 QA-T01 SES-AC01 SES-AC02 SES-AC03 UX-AC06 UX-AC07 UX-AC08 UX-AC09 UX-AC36',14:'UCS-T07 API-T06 SES-AC04 UX-AC10',15:'UCS-T07 API-T06 SES-AC05',16:'SEC-T11 API-T09 EMM-T07 EMM-T13 UX-AC12 UX-AC13',17:'UCS-T08 EMM-T01 EMM-T18 UX-AC14',18:'UCS-T09 UCS-T10 API-T10 EMM-T02 EMM-T03 EMM-T04 EMM-T06 EMM-T08 EMM-T09 EMM-T10 EMM-T19 EMM-T20 SES-AC08 UX-AC15',19:'QA-T05 SES-AC09 UX-AC11',20:'MM-T01 MM-T02 MM-T03 MM-T04 MM-T05 MM-T06 MM-T11 MM-T13 API-T11 QA-T02 QA-T03 QA-T04 SES-AC06 SES-AC07 SES-AC11 SES-AC12 SES-AC13 SES-AC20 UX-AC16 UX-AC17',21:'MM-T07 MM-T08 MM-T09 MM-T10 UCS-T12 UCS-T21 QA-T05 SES-AC10 RES-AC09 RES-AC16 UX-AC19',22:'RES-AC01 RES-AC02 RES-AC03 RES-AC04 RES-AC05 RES-AC06 RES-AC07 RES-AC08 RES-AC09 RES-AC10 RES-AC11 RES-AC12 RES-AC13 RES-AC14 RES-AC15 RES-AC18 RES-AC19 RES-AC20 RES-AC21 RES-AC22 RES-AC23 RES-AC29 UX-AC21 UX-AC38',23:'RES-AC14 RES-AC16 RES-AC17 RES-AC19 RES-AC20 RES-AC27 UX-AC22 UX-AC23',24:'QA-T10',25:'QA-T10',26:'UCS-T13 UCS-T14 DB-T07 DB-T16 API-T12 EMM-T14 SES-AC15 SES-AC17 SES-AC19 RES-AC24 UX-AC24 UX-AC25',27:'DB-T08 QA-T10',28:'UCS-T15 API-T13 MM-T12 EMM-T15 SES-AC14 RES-AC25 UX-AC26',29:'QA-T10 QA-T13 UX-AC16 UX-AC17 UX-AC40',30:'UCS-T16 API-T17 QA-T16 UX-AC18 UX-AC33',31:'UCS-T17 API-T14 QA-T14 RES-AC28',32:'UCS-T18 API-T15 DB-T17 UX-AC27 UX-AC28',33:'UCS-T19 QA-T06 SES-AC18 UX-AC20',34:'DB-T15 SEC-T17 QA-T11',35:'QA-T17 UX-AC34',36:'SEC-T12 EMM-T05 EMM-T11 UX-AC28',41:'SEC-T01',42:'QA-T09 UCS-T05',43:'API-T23 SEC-T16 QA-T11',44:'UCS-T20 DB-T20 SEC-T13 API-T18 EMM-T12 EMM-T16 UX-AC39'}
# Direct tables are proposed by story, not a claim every operation writes all tables.
T={1:'iam.users iam.sessions',2:'iam.sessions',3:'iam.memberships iam.membership_roles iam.sessions organization.organizations',4:'organization.organizations',5:'organization.departments',6:'iam.users iam.memberships',7:'iam.roles iam.permissions iam.role_permissions iam.platform_roles iam.membership_roles',8:'catalog.frameworks catalog.framework_versions catalog.functions catalog.categories catalog.subcategories catalog.methodology_versions catalog.instrument_versions catalog.questions catalog.question_prompts catalog.rubric_criteria catalog.recommendation_rules',9:'catalog.frameworks catalog.framework_versions catalog.functions catalog.categories catalog.subcategories catalog.instrument_versions catalog.questions catalog.question_prompts catalog.rubric_criteria',10:'assessment.assessments assessment.assessment_revisions assessment.revision_departments assessment.assessment_units',11:'assessment.assessment_assignments',12:'assessment.assessment_revisions assessment.assessment_units',13:'assessment.responses assessment.criterion_checks assessment.response_history',14:'assessment.assessment_units assessment.responses assessment.response_history',15:'assessment.assessment_units assessment.responses assessment.response_history',16:'evidence.evidence_items evidence.evidence_files evidence.evidence_links system.jobs',17:'evidence.evidence_reviews evidence.evidence_links',18:'evidence.unit_reviews assessment.criterion_checks',19:'assessment.targets',20:'analysis.result_snapshots analysis.aggregate_results analysis.unit_results',21:'analysis.unit_results assessment.targets',22:'catalog.recommendation_rules analysis.recommendations analysis.recommendation_revisions',23:'analysis.recommendations analysis.recommendation_revisions',24:'assessment.assessment_revisions',25:'assessment.assessment_revisions',26:'assessment.assessment_revisions analysis.result_snapshots analysis.aggregate_results analysis.unit_results',27:'assessment.assessment_revisions',28:'assessment.assessment_revisions assessment.assessment_units assessment.response_history analysis.result_snapshots',29:'analysis.result_snapshots analysis.aggregate_results analysis.unit_results',30:'analysis.aggregate_results analysis.unit_results',31:'reporting.reports system.jobs',32:'reporting.reports system.jobs',33:'analysis.result_snapshots analysis.aggregate_results analysis.unit_results',34:'audit.events audit.platform_events',35:'system.instance_settings system.organization_settings iam.users',36:'evidence.evidence_items evidence.evidence_files evidence.evidence_links',41:'iam.users',42:'assessment.response_history',43:'reporting.reports system.jobs',44:'evidence.evidence_items evidence.evidence_files evidence.evidence_links system.jobs'}
# Crosscutting enabled capabilities and candidate tests; not RF substitutes.
ENM={1:('system.jobs','DB-T14 QA-T12 SEC-T19','SYS-01'),2:('iam.permissions iam.role_permissions audit.events audit.platform_events','DB-T01 DB-T02 DB-T03 DB-T11 SEC-T03 SEC-T04 SEC-T05 SEC-T06 API-T02 API-T03 API-T19 API-T20 UX-AC30 UX-AC37 SES-AC16 RES-AC20 EMM-T11','SYS-01'),3:('','SEC-T20 QA-T12',''),4:('catalog.instrument_versions catalog.rubric_criteria catalog.recommendation_rules','DB-T06 DB-T18 SEC-T23 RES-AC26 UCS-T04','ADM-03'),5:('system.jobs system.idempotency_keys evidence.evidence_files reporting.reports','DB-T12 DB-T13 API-T08 API-T24 SEC-T11 SEC-T15 SEC-T16',''),6:('analysis.aggregate_results analysis.unit_results analysis.result_snapshots','MM-T01 MM-T02 MM-T03 MM-T04 MM-T05 MM-T06 MM-T07 MM-T08 MM-T09 MM-T10 MM-T11 MM-T12 MM-T13 QA-T01 QA-T02 QA-T03 QA-T04 QA-T05 QA-T06',''),7:('system.jobs audit.events','DB-T14 SEC-T21 SEC-T22 EMM-T17 QA-T15','SYS-01'),8:('','SEC-T24 API-T22 SEC-T07 SEC-T08 SEC-T09 SEC-T10','SYS-01'),9:('','QA-T13 QA-T14 QA-T15 QA-T16 QA-T17 UX-AC31 UX-AC32 UX-AC33 UX-AC35','SYS-01'),10:('catalog.instrument_versions','QA-T18 QA-T19 QA-T20','')}
# Security control-to-test suggestions by meaning, not ASVS mapping.
CM={1:'SEC-T01 API-T01',2:'SEC-T01 UCS-T01',3:'SEC-T02 UX-AC03',4:'SEC-T03 API-T02',5:'SEC-T04 SEC-T05 API-T03 API-T04 API-T20 UX-AC30',6:'SEC-T06 DB-T01 DB-T02 DB-T03 DB-T11',7:'SEC-T05 UCS-T03 API-T20',8:'SEC-T07 API-T05 API-T19',9:'SEC-T08',10:'SEC-T09',11:'SEC-T10 SEC-T22',12:'SEC-T10',13:'SEC-T11 DB-T13 EMM-T13',14:'SEC-T12 API-T09 UCS-T08',15:'SEC-T13 DB-T20 API-T18',16:'SEC-T14 DB-T07 DB-T08 API-T12',17:'SEC-T15 API-T07 API-T08 API-T24',18:'SEC-T16 API-T14 API-T15 API-T23',19:'SEC-T17 DB-T15',20:'SEC-T18 QA-T13',21:'SEC-T19',22:'SEC-T20',23:'SEC-T21',24:'SEC-T22 DB-T14',25:'SEC-T23 DB-T06 DB-T18',26:'SEC-T24'}
# rules, with test links specific enough to identify gaps, not blanket coverage.
rules=[]
EVnames=['Evidencia no incrementa score','Seguridad archivo independiente de calidad','Calidad individual independiente de suficiencia','Solo EV autorizado valida suficiencia','Evidencias respaldan múltiples criterios','No reutilizar entre tenants sin procedimiento autorizado','No sobrescribir archivo original','Conservar revisiones','Cambios invalidan suficiencia','EVI no modifica MMI','Cierre formal requiere respaldo','Purga autorizada y auditada','No recalcular historia','No aprobar por cantidad de archivos','Falta de información no equivale a ausencia']
EVtests=['SES-AC08 RES-AC27','EMM-T01','EMM-T02','SEC-T05','EMM-T20','EMM-T11','EMM-T17','EMM-T18','EMM-T04 EMM-T05 EMM-T12','QA-T04 SES-AC08','UCS-T13 DB-T16','EMM-T16 DB-T20','EMM-T15 SES-AC14','EMM-T02 QA-T04','SES-AC03 EMM-T08']
REnames=['Determinismo','Regla versionada','Transición incremental','Pendiente no es cero','Excluir N/A aprobado y fuera de alcance','Sin brecha no hay acción automática','GPI base','Elevación no modifica GPI','No duplicar','Conservar historial','Invalidar aprobación obsoleta','Justificar recomendación manual','Aprobación no incrementa MMI','GPI no es riesgo','Conservar recomendaciones históricas','No inventar reglas','No reconciliar desde entrada incompleta','Aislamiento tenant']
REtests=['RES-AC12','RES-AC07 RES-AC26','RES-AC01 RES-AC02','RES-AC04','RES-AC05','RES-AC03','RES-AC09 RES-AC16','RES-AC16','RES-AC13 RES-AC22','RES-AC15 RES-AC18 RES-AC19','RES-AC14 RES-AC17','RES-AC19','RES-AC27','UCS-T21','RES-AC25','RES-AC07 RES-AC26','RES-AC23','RES-AC20']
for pref,names,tt,rf,src in [('BR-EV',EVnames,EVtests,'RF-06','03.3:L1355–1369'),('BR-REC',REnames,REtests,'RF-10','03.5:L1414–1431')]:
 for n,(title,ts) in enumerate(zip(names,tt),1):rules.append({'id':f'{pref}-{n:03}','title':title,'requirement':rf,'candidate_tests':ts.split(),'source':src,'status':'REVIEW_REQUIRED'})
# explicit gaps: existing test is related but does not prove entire rule.
for r in rules:
 if r['id'] in ('BR-EV-001','BR-EV-004','BR-EV-005','BR-EV-007','BR-EV-010','BR-EV-012','BR-REC-002','BR-REC-007','BR-REC-012','BR-REC-017'):
  r['status']='PARTIAL_TEST_SEMANTICS'
# Existing implementation task IDs from 03.4 and 03.5; not generic invented task IDs.
tasks=[]
for pref,src,names,owners in [
 ('SES-TASK','03.4:L1371–1388','Modelos y objetos de valor;Validación estricta;Política acumulativa;Agregación;MMI MMP;ACI EVI;MGI GPI;Clasificación;Precisión y serialización;Integrar Assessment Catalog;Integrar Evidence;Validación cierre;Snapshots transaccionales;Integrar API;Pruebas de propiedades;Comparación histórica;Pruebas concurrencia;Integrar dashboard e informes',[20,13,13,20,20,20,21,20,20,13,18,26,26,20,20,33,26,29]),
 ('RES-TASK','03.5:§29','Modelos de dominio;Validación catálogo;Elegibilidad;Selección incremental;Integración MMAM;Prioridad;Deduplicación;Versionado vigencia;Recomendaciones manuales;Revisión aprobación;Persistencia transacciones;Cinco operaciones API;Auditoría autorización;Cierre snapshots;Interfaz recomendaciones;Informes;Dependencias orientativas;Pruebas unitarias e integración',[22,8,22,22,22,21,22,22,23,23,22,22,22,26,23,31,22,22])]:
 for n,(title,owner) in enumerate(zip(names.split(';'),owners),1):tasks.append({'id':f'{pref}-{n:02}','title':title,'story_candidate':f'US-{owner:03}','priority':'Should' if (pref,n) in [('SES-TASK',16),('RES-TASK',17)] else 'Must','scope':'1.0','source':src})
# build graph typed nodes and edges. Stable RTM identifiers for source rows without ID.
nodegroups={'requirement':req,'use_case':ucs,'story':stories,'api':api,'screen':screens,'table':entities,'test':tests,'security_control':controls,'enabler':en,'rule':rules,'task':tasks}
nodeids={x['id'] for arr in nodegroups.values() for x in arr}; edges=[]; seen=set()
def link(a,b,rel,origin,status='CANDIDATE'):
 if (a,b,rel) in seen:return
 assert a in nodeids,(a,b,rel);assert b in nodeids,(a,b,rel)
 seen.add((a,b,rel));edges.append({'from':a,'to':b,'relation':rel,'status':status,'source':origin})
for r in req:
 rid=r['id']
 for u in ucmap[rid]:link(rid,u,'described_by','06:§14','DOCUMENTED')
 for u in usmap[rid]:link(rid,u,'planned_by','07:§19','DOCUMENTED')
 for t in testmap[rid]:link(rid,t,'group_test','10:§28','DOCUMENTED')
 r['schemas']=schemas.get(rid,'')
modules={c[0][:5]:c[1] for i,c in rows('08',1341,1357)}
for r in req:r['module']=modules.get(r['id'],'')
link('RF-16','EN-002','supported_by','07:§19','DOCUMENTED')
for s in stories:
 sid=s['id'];n=int(sid[-3:]);link(s['uc'],sid,'realized_by','06/07: ID and purpose match')
 if n not in M:continue
 sc,ops=M[n]
 for screen in sc.split():link(sid,screen,'presented_in','13: screen inventory / RTM mapping')
 for op in ops:link(sid,api[op-1]['id'],'uses_api','08: operation catalog / RTM mapping')
 for t in ST[n].split():link(sid,t,'verified_by','10 / 03.3–03.5 / 13: RTM mapping')
 for t in T[n].split():link(sid,t,'uses_table','05: table purpose / RTM mapping')
# pair actual operation to screen from previous UI spec, separate from story-level link (avoid cartesian inference).
SM={
'AUTH-01':[1,2,5],'AUTH-02':[3,8,12],'AUTH-03':[4,6,7], 'ORG-01':[10,11,91,92],'ORG-02':[13,14,15],'ORG-03':[20,21,22,23,24], 'CAT-01':[25,26,27,28,29], 'ASM-01':[33], 'ASM-02':[34,28,13,21],'ASM-03':[35,36], 'ASM-04':[37,38,42], 'ASM-05':[39,40,41,21], 'ASM-06':[43], 'ASM-07':[44,45,46,47,48,49], 'ASM-08':[44,50,51,52], 'ASM-09':[43,53,54,55], 'EVD-01':[43,56], 'EVD-02':[56,57,58,59,60,65], 'EVD-03':[59,60,61,62], 'EVD-04':[56,63,64], 'EVD-05':[59,66], 'ANA-01':[37,70], 'ANA-02':[67,71], 'ANA-03':[68,69], 'ANA-04':[33,72], 'REC-01':[73,74], 'REC-02':[73,76,77], 'REC-03':[43,68,75], 'LIF-01':[78,79,80,81], 'LIF-02':[36,37,82,83], 'REP-01':[84,85,86,87,88,95], 'AUD-01':[93], 'ADM-01':[8,9], 'ADM-02':[16,17,18,19,20], 'ADM-03':[25,26,27,28,29,30,31,32], 'ADM-04':[89,90], 'ADM-05':[94], 'SYS-01':[]}
for sc,ops in SM.items():
 for op in ops:link(sc,api[op-1]['id'],'calls_api','13: prior proposed screen mapping / 08 exact operation')
for n,(tables,tt,ss) in ENM.items():
 eid=f'EN-{n:03}'
 for t in tables.split():link(eid,t,'supports_table','07:§10 / RTM mapping')
 for t in tt.split():link(eid,t,'verified_by','07:§10 / RTM mapping')
 for s in ss.split():link(eid,s,'supports_screen','07:§10 / RTM mapping')
for op in (96,97):link('EN-007',api[op-1]['id'],'uses_api','08:§7.11 / operational')
for n,tt in CM.items():
 for t in tt.split():link(f'SEC-{n:02}',t,'verified_by','09: control and test purpose / RTM mapping')
for r in rules:
 link(r['requirement'],r['id'],'constrained_by',r['source'],'DOCUMENTED_GROUP_CONTEXT')
 for t in r['candidate_tests']:link(r['id'],t,'verified_by','RTM semantic mapping; check full assertions')
for t in tasks:link(t['story_candidate'],t['id'],'implemented_by','03.4/03.5 task catalog / RTM mapping')
# Seven initially unlinked test IDs: candidate links based on exact test titles, preserved in findings.
repair={'DB-T04':'US-013','DB-T05':'US-013','DB-T09':'US-018','DB-T10':'US-020','DB-T19':'US-031','UCS-T11':'US-020','API-T16':'EN-002'}
initial_unlinked=[t for t in repair if not any(e['to']==t for e in edges)]
for t,s in repair.items():link(s,t,'verified_by','RTM corrective candidate; original test title')
link('US-040','UCS-T22','verified_by','06:§16 / v2.0 follow-up')
# missing test links: list rather than attach generic edges.
write('requirements',req);write('use_cases',ucs);write('stories',stories);write('api_operations',api);write('screens',screens);write('tables',entities);write('tests',tests);write('security_controls',controls);write('enablers',en);write('rules',rules);write('tasks',tasks);write('edges',edges)
# Generate forward and reverse flattened views, retain labels and provenance in normalized edges.
byfrom=collections.defaultdict(list);byto=collections.defaultdict(list)
for e in edges:byfrom[e['from']].append(e);byto[e['to']].append(e)
def targets(a,rel):return sorted({e['to'] for e in byfrom[a] if e['relation']==rel})
master=[]
for r in req:
 rid=r['id'];st=usmap[rid]
 def merged(rel):return sorted(set(x for s in st for x in targets(s,rel)))
 master.append({'id':rid,'name':r['name'],'scope':r['scope'],'use_cases':ucmap[rid],'stories':st,'module':r['module'],'schemas':r['schemas'],'tables_candidate':merged('uses_table'),'api_candidate':merged('uses_api'),'screens_candidate':merged('presented_in'),'documented_group_tests':testmap[rid],'story_tests_candidate':merged('verified_by'),'status':'DEFERRED' if r['scope']=='2.0' else 'PARTIAL_SRS_PENDING','execution':'NOT_RUN_PRODUCT'})
write('rtm_master',master)
smaster=[]
for s in stories:
 sid=s['id'];smaster.append({**s,'requirements':[e['from'] for e in byto[sid] if e['relation']=='planned_by'],'screens':targets(sid,'presented_in'),'api':targets(sid,'uses_api'),'tables':targets(sid,'uses_table'),'tests':targets(sid,'verified_by'),'tasks':targets(sid,'implemented_by'),'status':'DEFERRED' if s['scope']=='2.0' else 'CANDIDATE','execution':'NOT_RUN_PRODUCT'})
write('rtm_stories',smaster)
rev=[]
for group,arr in nodegroups.items():
 for n in arr:
  id=n['id']; rev.append({'id':id,'kind':group,'incoming':sorted(set(e['from'] for e in byto[id])),'outgoing':sorted(set(e['to'] for e in byfrom[id])),'in_degree':len(byto[id]),'out_degree':len(byfrom[id]),'source':n['source']})
write('reverse_index',rev)
# Candidate orphan findings are data, not proof of missing implementation.
orphans=[r for r in rev if r['in_degree']==0 and r['kind'] in ('api','screen','table','test') and not (r['id']=='UCS-T22')]
write('unlinked_artifacts',orphans)
summary={k:len(v) for k,v in nodegroups.items()};summary.update({'edges':len(edges),'documented_or_context_edges':sum(e['status']!='CANDIDATE' for e in edges),'candidate_edges':sum(e['status']=='CANDIDATE' for e in edges),'initial_tests':123,'additional_tests':len(tests)-123,'test_catalog_total':len(tests),'unlinked_artifacts':len(orphans),'unlinked_ids':[r['id'] for r in orphans],'v1_requirements':sum(r['scope']=='1.0' for r in req),'v1_stories':sum(s['scope']=='1.0' for s in stories),'v1_ucs':sum(u['scope']=='1.0' for u in ucs),'user_api_with_screen':sum(bool([e for e in byto[a['id']] if e['relation']=='calls_api']) for a in api),'product_verified_count':0,'srs_original_available':False,'initial_unlinked_tests':initial_unlinked})
(DATA/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
(DATA/'source_manifest.json').write_text(json.dumps(SRC,ensure_ascii=False,indent=2)+'\n')
print(summary)
print('orphans',orphans)
