"""MMAM candidate reference, not the production service or an approved instrument."""
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional

STATES = {'PENDING','SCORED','NA_REQUESTED','NA_APPROVED'}
FUNCTIONS = ('GV','ID','PR','DE','RS','RC')
FINDINGS = {'MET','NOT_MET','UNKNOWN'}

def require(condition, code):
    if not condition: raise ValueError(code)

def is_level(x): return type(x) is int and 0 <= x <= 5

def ratio(n,d): return Fraction(n,d) if d else None

def decimal2(x):
    """Exact half-up (ties away from zero), no float or context rounding."""
    if x is None: return None
    x=Fraction(x); q,r=divmod(abs(x.numerator)*100,x.denominator)
    q+=int(2*r>=x.denominator)
    return ('-' if x<0 and q else '')+f'{q//100}.{q%100:02d}'

def classify(mmi):
    if mmi is None: return None
    require(0<=mmi<=5,'INVALID_MMI')
    return ('VERY_LOW','LOW','INTERMEDIATE','ADVANCED','HIGH')[min(4,int(mmi))]

@dataclass(frozen=True)
class Unit:
    code: str
    in_scope: bool
    state: str
    score: Optional[int] = None
    backed: bool = False
    target_score: Optional[int] = None
    target_approved: bool = False
    importance: Optional[int] = None
    weight: int = 1
    @property
    def category(self): return self.code.split('-')[0]
    @property
    def function(self): return self.code.split('.')[0]

def validate(units, catalog):
    # catalog is an already validated, version-pinned set from Catalog; not supplied by client.
    require(all(type(c) is str and len(c.split('-'))==2 and c.split('.')[0] in FUNCTIONS and '.' in c.split('-')[0] for c in catalog),'INVALID_CATALOG')
    require(all(isinstance(u,Unit) and type(u.code) is str for u in units),'INVALID_UNIT')
    require(len({u.code for u in units})==len(units),'DUPLICATE_UNIT')
    require({u.code for u in units}==set(catalog),'CATALOG_MISMATCH')
    for u in units:
        require(type(u.in_scope) is bool and type(u.backed) is bool and type(u.target_approved) is bool,'INVALID_BOOLEAN')
        require(type(u.weight) is int and u.weight==1,'UNSUPPORTED_WEIGHT')
        require(u.state in STATES,'INVALID_STATE')
        require(is_level(u.score) if u.state=='SCORED' else u.score is None,'INVALID_SCORE')
        require(not u.backed or (u.in_scope and u.state=='SCORED'),'INVALID_BACKING')
        require(u.target_score is None or is_level(u.target_score),'INVALID_TARGET')
        require(not u.target_approved or (u.target_score is not None and u.in_scope and u.state!='NA_APPROVED'),'INVALID_TARGET_APPROVAL')
        require(u.importance is None or (type(u.importance) is int and 1<=u.importance<=3),'INVALID_IMPORTANCE')

def suggest(levels, *, absence_confirmed=False, material_conflict=False):
    """Levels 1..5 from aggregated mandatory findings; informational only.
    Assumes semantic findings already corroborated. Human confirms score and Evidence approves backing separately.
    """
    require(len(levels)==5 and all(x in FINDINGS for x in levels),'INVALID_FINDINGS')
    require(type(absence_confirmed) is bool and type(material_conflict) is bool,'INVALID_BOOLEAN')
    if material_conflict or (absence_confirmed and 'MET' in levels): return {'score':None,'lower_bound':None,'reason':'CONFLICT'}
    k=next((i for i,x in enumerate(levels) if x!='MET'),5)
    if absence_confirmed and levels[0]=='NOT_MET': return {'score':0,'lower_bound':0,'reason':'ABSENCE_CONFIRMED'}
    if k==0: return {'score':None,'lower_bound':None,'reason':'INSUFFICIENT_FINDINGS'}
    if k<5 and levels[k]=='UNKNOWN': return {'score':None,'lower_bound':k,'reason':'NEXT_LEVEL_UNKNOWN'}
    return {'score':k,'lower_bound':k,'reason':'CANDIDATE'}

def unit_gap(u):
    if not(u.in_scope and u.state=='SCORED' and u.target_approved): return {'gap':None,'gpi':None,'priority':None}
    g=max(0,u.target_score-u.score)
    p=0 if g==0 else (g*u.importance if u.importance is not None else None)
    return {'gap':g,'gpi':p,'priority':None if p is None else 'NONE' if p==0 else 'LOW' if p<=3 else 'MEDIUM' if p<=7 else 'HIGH'}

def aggregate(units,kind='GLOBAL',code='GLOBAL'):
    s=[u for u in units if u.in_scope]; q=[u for u in s if u.state=='SCORED']; na=sum(u.state=='NA_APPROVED' for u in s)
    pairs=[u for u in q if u.target_approved]; gaps=[unit_gap(u)['gap'] for u in pairs]
    backed=sum(u.backed for u in q); ss=sum(u.score*u.weight for u in q); sw=sum(u.weight for u in q)
    gs=sum(g*u.weight for g,u in zip(gaps,pairs)); gw=sum(u.weight for u in pairs)
    mmi=ratio(ss,sw)
    return {'group_kind':kind,'group_code':code,'counts':{'scope_count':len(s),'scored_count':len(q),'na_count':na,'pending_count':len(s)-len(q)-na,'backed_count':backed,'paired_count':len(pairs),'positive_gap_count':sum(g>0 for g in gaps),'out_of_scope_count':len(units)-len(s)},'score_sum':ss,'score_weight_sum':sw,'gap_sum':gs,'gap_weight_sum':gw,'mmi':mmi,'mmp':None if mmi is None else mmi*20,'aci':ratio(100*len(q),len(s)-na),'evi':ratio(100*backed,len(q)),'mgi':ratio(gs,gw),'classification':classify(mmi),'distribution':[sum(u.score==i for u in q) for i in range(6)]}

def calculate(units,catalog):
    units=tuple(units); catalog=tuple(catalog)
    require(len(set(catalog))==len(catalog),'DUPLICATE_CATALOG_CODE')
    validate(units,catalog)
    rows=sorted(units,key=lambda u:u.code)
    return {'global':aggregate(rows),'functions':[aggregate([u for u in rows if u.function==f],'FUNCTION',f) for f in FUNCTIONS], 'categories':[aggregate([u for u in rows if u.category==c],'CATEGORY',c) for c in sorted({u.category for u in rows})], 'units':[{'code':u.code,**unit_gap(u)} for u in rows if u.in_scope]}

def wire(x):
    if isinstance(x,dict): return {k:wire(v) for k,v in x.items()}
    if isinstance(x,list): return [wire(v) for v in x]
    if isinstance(x,Fraction): return decimal2(x)
    return x

def mathematical_blockers(units,catalog):
    units=tuple(units); calculate(units,catalog)
    s=[u for u in units if u.in_scope]; a=[u for u in s if u.state!='NA_APPROVED']; q=[u for u in a if u.state=='SCORED']
    blockers=[]
    if not q: blockers.append('NO_SCORED_UNITS')
    if any(u.state in {'PENDING','NA_REQUESTED'} for u in a): blockers.append('PENDING_UNITS')
    if any(not u.backed for u in q): blockers.append('UNBACKED_UNITS')
    if any(not u.target_approved for u in a): blockers.append('UNAPPROVED_TARGETS')
    if any(unit_gap(u)['gap'] not in (None,0) and u.importance is None for u in q): blockers.append('MISSING_IMPORTANCE')
    return blockers

def evolution(previous,current,*,compatibility_verified):
    """Caller verifies tenant, snapshots, versions, scope, scored set, weights, coverage and comparability."""
    require(type(compatibility_verified) is bool,'INVALID_BOOLEAN')
    if not compatibility_verified or previous is None or current is None: return None
    require(isinstance(previous,Fraction) and isinstance(current,Fraction) and 0<=previous<=5 and 0<=current<=5,'INVALID_MMI')
    return current-previous
