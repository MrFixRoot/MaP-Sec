"""MMAM protocol v0.1.0: descriptive analysis, not an approval engine.
Input files contain only pseudonymous IDs. One frozen version and round per run.
"""
import argparse, csv, json, math, random
from collections import Counter, defaultdict
from pathlib import Path
DIMS=('relevance','clarity','coverage','cumulative_logic','verifiability','applicability')
STATES={'SCORED','PENDING','NA_APPROVED'}

def aiken(ratings):
    if not ratings or any(type(x) is not int or not 1<=x<=4 for x in ratings): raise ValueError('Ratings must be integers 1–4')
    n=len(ratings); m=3*n; v=sum(x-1 for x in ratings)/m; z=1.95996398454
    den=1+z*z/m; mid=(v+z*z/(2*m))/den
    rad=z*math.sqrt(v*(1-v)/m+z*z/(4*m*m))/den
    return {'n':n,'v':v,'ci95':[max(0,mid-rad),min(1,mid+rad)]}

def agreement(pairs):
    if not pairs:return {'n':0,'exact':None,'within_one':None,'major':None,'mae':None,'kappa_linear':None,'kappa_quadratic':None,'matrix':[[0]*6 for _ in range(6)]}
    if any(type(a) is not int or type(b) is not int or not(0<=a<=5 and 0<=b<=5) for a,b in pairs):raise ValueError('Scores must be integers 0–5')
    n=len(pairs); mat=[[0]*6 for _ in range(6)]
    for a,b in pairs:mat[a][b]+=1
    rows=[sum(r) for r in mat];cols=[sum(mat[i][j] for i in range(6)) for j in range(6)]
    def k(power):
        obs=sum(mat[i][j]*abs(i-j)**power for i in range(6) for j in range(6))/n
        exp=sum(rows[i]*cols[j]*abs(i-j)**power for i in range(6) for j in range(6))/n**2
        return None if exp==0 else 1-obs/exp
    dif=[abs(a-b) for a,b in pairs]
    return {'n':n,'exact':sum(x==0 for x in dif)/n,'within_one':sum(x<=1 for x in dif)/n,'major':sum(x>=2 for x in dif)/n,'mae':sum(dif)/n,'kappa_linear':k(1),'kappa_quadratic':k(2),'matrix':mat}

def load(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def unique(rows,keys):
    seen=set()
    for r in rows:
        key=tuple(r[k].strip() for k in keys)
        if any(not x for x in key) or key in seen:raise ValueError(f'Blank or duplicate key: {key}')
        seen.add(key)

def frozen(rows):
    for key in ('instrument_version','instrument_sha256','round_id'):
        vals={r[key].strip() for r in rows}
        if len(vals)!=1 or '' in vals:raise ValueError(f'One nonblank {key} required')
    h=rows[0]['instrument_sha256'];
    if len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('Invalid SHA-256 format')
    return {k:rows[0][k] for k in ('instrument_version','instrument_sha256','round_id')}

def expert(rows,planned):
    if planned<8:raise ValueError('Protocol requires planned panel >=8 per rubric')
    if not rows:raise ValueError('No expert ratings')
    meta=frozen(rows);unique(rows,('rubric_id','expert_id'))
    groups=defaultdict(list)
    for r in rows:
        if r['critical_issue'] not in ('YES','NO'):raise ValueError('critical_issue must be YES or NO')
        if r['critical_issue']=='YES' and not r['comment'].strip():raise ValueError('Critical issue requires comment')
        groups[r['rubric_id']].append(r)
    out={}
    for code,rr in sorted(groups.items()):
        if len(rr)>planned:raise ValueError('More judges than planned for '+code)
        result={};critical=any(r['critical_issue']=='YES' for r in rr)
        for d in DIMS:
            vals=[int(r[d]) for r in rr if r[d].strip()]
            s=aiken(vals) if vals else {'n':0,'v':None,'ci95':[None,None]}
            s['missing']=planned-s['n'];s['screen']='REVIEW' if critical or s['n']!=planned or s['v'] is None or s['v']<.8 or s['ci95'][0]<.6 else 'CANDIDATE_ACCEPT'
            result[d]=s
        out[code]={'critical_issue_reported':critical,'dimensions':result}
    return {**meta,'planned_per_rubric':planned,'rubrics_observed':len(out),'results':out,'warning':'Not a coverage, translation, criterion or approval check. Review all 106 rubrics against assignment roster; CANDIDATE_ACCEPT is preliminary.'}

def bootstrap(clusters,B=2000,seed=431):
    ids=sorted(clusters);rng=random.Random(seed);keys=('exact','within_one','major','mae','kappa_linear','kappa_quadratic')
    if len(ids)<10:return {'clusters':len(ids),'ci95':None,'reason':'Fewer than 10 independent clusters; descriptive only'}
    vals={k:[] for k in keys}
    for _ in range(B):
        s=agreement([p for cid in rng.choices(ids,k=len(ids)) for p in clusters[cid]])
        for k in keys:
            if s[k] is not None:vals[k].append(s[k])
    def quant(a,p):
        a=sorted(a);i=(len(a)-1)*p;j=int(i);return a[j]+(a[min(j+1,len(a)-1)]-a[j])*(i-j)
    return {'clusters':len(ids),'replicates':B,'seed':seed,'ci95':{k:[quant(v,.025),quant(v,.975)] if len(v)>=.95*B else None for k,v in vals.items()},'valid_replicates':{k:len(v) for k,v in vals.items()}}

def paired(rows):
    if not rows:raise ValueError('No paired ratings')
    meta=frozen(rows);unique(rows,('unit_id',))
    for key in ('evaluator_a','evaluator_b','sample_type'):
        if len({r[key] for r in rows})!=1 or not rows[0][key].strip():raise ValueError('One fixed evaluator pair and sample type per run')
    if rows[0]['evaluator_a']==rows[0]['evaluator_b']:raise ValueError('Evaluators must differ')
    if rows[0]['sample_type'] not in ('VIGNETTE','PILOT'):raise ValueError('Invalid sample type')
    states=Counter();pairs=[];clusters=defaultdict(list);allclusters=set()
    for r in rows:
        if not r['cluster_id'].strip() or not r['subcategory_code'].strip():raise ValueError('Missing cluster/code')
        allclusters.add(r['cluster_id']);a,b=r['state_a'],r['state_b']
        if a not in STATES or b not in STATES:raise ValueError('Unknown state')
        scores=[]
        for state,field in ((a,'score_a'),(b,'score_b')):
            raw=r[field].strip()
            if state=='SCORED':
                x=int(raw)
                if not 0<=x<=5:raise ValueError('Score out of range')
                scores.append(x)
            elif raw:raise ValueError('Non-scored status must have blank score')
        states[(a,b)]+=1
        if a==b=='SCORED':pairs.append(tuple(scores));clusters[r['cluster_id']].append(tuple(scores))
    return {**meta,'sample_type':rows[0]['sample_type'],'evaluator_pair':[rows[0]['evaluator_a'],rows[0]['evaluator_b']],'total_units':len(rows),'total_clusters':len(allclusters),'state_agreement':sum(n for (a,b),n in states.items() if a==b)/len(rows),'state_matrix':{a:{b:states[a,b] for b in sorted(STATES)} for a in sorted(STATES)},'numeric_pair_fraction':len(pairs)/len(rows),'numeric':agreement(pairs),'uncertainty':bootstrap(clusters),'warning':'Only both-SCORED pairs enter numeric agreement. Cluster bootstrap conditional on numeric pairs, fixed raters; small or nonrandom samples do not establish population validity.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['expert','paired']);p.add_argument('csv');p.add_argument('--planned',type=int,default=8);p.add_argument('--output',required=True);a=p.parse_args()
    result=expert(load(a.csv),a.planned) if a.mode=='expert' else paired(load(a.csv))
    with open(a.output,'x',encoding='utf-8') as f:json.dump(result,f,indent=2,ensure_ascii=False,allow_nan=False)
if __name__=='__main__':main()
