"""Candidate pure recommendation selector. No DB, API, authorization or real catalog."""
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
import re

STATES = {'PENDING','SCORED','NA_REQUESTED','NA_APPROVED'}
PRIORITIES = ('LOW','MEDIUM','HIGH')
CODE = re.compile(r'(GV|ID|PR|DE|RS|RC)\.[A-Z]{2}-\d{2}')
HASH = re.compile(r'[0-9a-f]{64}')

def require(condition, code):
    if not condition: raise ValueError(code)

def nonempty(value): return type(value) is str and bool(value.strip())
def level(value): return type(value) is int and 0 <= value <= 5

def digest(value):
    # Candidate canonicalization for this restricted payload only.
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',',':'), allow_nan=False).encode('utf-8')).hexdigest()

@dataclass(frozen=True)
class Context:
    organization_id: str
    revision_id: str
    instrument_hash: str
    methodology_version: str
    policy_version: str

@dataclass(frozen=True)
class Unit:
    code: str
    in_scope: bool
    state: str
    score: int | None = None
    backed: bool = False
    target: int | None = None
    target_approved: bool = False
    importance: int | None = None
    # Server-derived material input fingerprint, includes scope, criteria, backing, findings and objective provenance.
    basis_hash: str = ''

@dataclass(frozen=True)
class Rule:
    code: str
    next_level: int
    action_es: str
    action_en: str
    criterion_ids: tuple[str,...]
    # Advisory capability dependencies; not a task scheduler.
    dependencies: tuple[tuple[str,int],...] = ()
    @property
    def rule_id(self): return f'REC-{self.code}-L{self.next_level}'

def priority(gpi):
    return None if gpi is None else 'LOW' if gpi<=3 else 'MEDIUM' if gpi<=7 else 'HIGH'

def elevate(base, requested, reason):
    require(base in (*PRIORITIES,None),'INVALID_PRIORITY')
    if requested is None: return base
    require(requested in PRIORITIES and base is not None and PRIORITIES.index(requested)>PRIORITIES.index(base),'INVALID_OVERRIDE')
    require(nonempty(reason),'OVERRIDE_REASON_REQUIRED')
    return requested

def validate(context, units, rules):
    require(all(nonempty(getattr(context,k)) for k in ('organization_id','revision_id','methodology_version','policy_version')) and isinstance(context.instrument_hash,str) and HASH.fullmatch(context.instrument_hash),'INVALID_CONTEXT')
    by_code={}
    for u in units:
        require(isinstance(u,Unit) and isinstance(u.code,str) and CODE.fullmatch(u.code),'INVALID_UNIT')
        require(u.code not in by_code,'DUPLICATE_UNIT')
        require(type(u.in_scope) is bool and type(u.backed) is bool and type(u.target_approved) is bool,'INVALID_BOOLEAN')
        require(u.state in STATES and (level(u.score) if u.state=='SCORED' else u.score is None),'INVALID_STATE_SCORE')
        require(not u.backed or (u.in_scope and u.state=='SCORED'),'INVALID_BACKING')
        require(u.target is None or level(u.target),'INVALID_TARGET')
        require(not u.target_approved or (u.in_scope and u.state!='NA_APPROVED' and u.target is not None),'INVALID_TARGET_APPROVAL')
        require(u.importance is None or (type(u.importance) is int and 1<=u.importance<=3),'INVALID_IMPORTANCE')
        require(isinstance(u.basis_hash,str) and HASH.fullmatch(u.basis_hash),'INVALID_BASIS')
        by_code[u.code]=u
    lookup={}
    for r in rules:
        require(isinstance(r,Rule) and r.code in by_code and type(r.next_level) is int and 1<=r.next_level<=5,'INVALID_RULE')
        k=(r.code,r.next_level)
        require(k not in lookup,'DUPLICATE_RULE')
        require(nonempty(r.action_es) and nonempty(r.action_en) and bool(r.criterion_ids) and all(nonempty(c) for c in r.criterion_ids) and len(set(r.criterion_ids))==len(r.criterion_ids),'INVALID_RULE_CONTENT')
        require(len(set(r.dependencies))==len(r.dependencies),'DUPLICATE_DEPENDENCY')
        for code,minimum in r.dependencies:
            require(code in by_code and code!=r.code and type(minimum) is int and 1<=minimum<=5,'INVALID_DEPENDENCY')
        lookup[k]=r
    return by_code, lookup

def dependency_status(u, minimum):
    if not u.in_scope or u.state=='NA_APPROVED': return 'NOT_ASSESSED'
    if u.state!='SCORED' or not u.backed: return 'UNVERIFIED'
    return 'MET' if u.score>=minimum else 'UNMET'

def generate(context, units, rules):
    """Input is the full pinned revision; catalog coverage and criterion semantics validated upstream.
    Return proposals and explicit diagnostics; no writes. Partial fixture catalogs are allowed here.
    """
    by_code,lookup=validate(context,tuple(units),tuple(rules))
    proposals=[]; diagnostics=[]
    for code,u in sorted(by_code.items()):
        if not u.in_scope or u.state=='NA_APPROVED': continue
        reason=None
        if u.state!='SCORED': reason='ASSESSMENT_PENDING'
        elif not u.target_approved: reason='TARGET_PENDING'
        elif u.score>=u.target: continue
        elif (code,u.score+1) not in lookup: reason='MISSING_RULE'
        if reason:
            diagnostics.append({'code':code,'reason':reason}); continue
        r=lookup[(code,u.score+1)]
        gap=u.target-u.score; gpi=None if u.importance is None else gap*u.importance
        deps=[{'code':c,'minimum':m,'status':dependency_status(by_code[c],m)} for c,m in sorted(r.dependencies)]
        # Logical identity excludes mutable score/target and global revision counter; rule transition is in rule_id.
        key=digest([context.organization_id,context.revision_id,context.instrument_hash,r.rule_id])
        # Normalize set-like inputs for order independence.
        rule_payload=asdict(r); rule_payload['criterion_ids']=sorted(r.criterion_ids); rule_payload['dependencies']=sorted(r.dependencies)
        basis=digest({'context':asdict(context),'unit':asdict(u),'rule':rule_payload,'dependencies':[(d,by_code[d['code']].basis_hash) for d in deps]})
        proposals.append({'key':key,'basis_hash':basis,'rule_id':r.rule_id,'code':code,'score':u.score,'target':u.target,'next_level':u.score+1,'gap':gap,'importance':u.importance,'gpi':gpi,'base_priority':priority(gpi),'provisional':not u.backed,'action':{'es':r.action_es,'en':r.action_en},'criterion_ids':sorted(r.criterion_ids),'dependencies':deps})
        if not u.backed: diagnostics.append({'code':code,'reason':'BACKING_PENDING'})
        if gpi is None: diagnostics.append({'code':code,'reason':'IMPORTANCE_PENDING'})
    proposals.sort(key=lambda p:(p['gpi'] is None,-(p['gpi'] or 0),-p['gap'],-(p['importance'] or 0),p['code'],p['rule_id']))
    return {'proposals':proposals,'diagnostics':diagnostics}

def reconcile(existing, proposals):
    """Plan only; existing rows are active automatic records from the same authorized revision.
    On basis change preserve history and manual edits; service must obtain new human review.
    """
    old={}; new={}
    for collection, dest in ((existing,old),(proposals,new)):
        for row in collection:
            require(row['key'] not in dest,'DUPLICATE_KEY'); dest[row['key']]=row
    return [{'key':k,'operation':('CREATE' if k not in old else 'SUPERSEDE' if k not in new else 'KEEP' if old[k]['basis_hash']==new[k]['basis_hash'] else 'REVIEW_REQUIRED')} for k in sorted(old.keys()|new.keys())]
