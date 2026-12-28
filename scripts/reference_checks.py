"""Candidate reference primitives for review only, not production MMAM or auth."""
from fractions import Fraction
import hashlib,json,unicodedata

def normalized(obj):
    if obj is None or type(obj) in (bool,int): return obj
    if type(obj) is str: return unicodedata.normalize('NFC',obj)
    if type(obj) is list: return [normalized(x) for x in obj]
    if type(obj) is dict:
        result={}
        for k,v in obj.items():
            if type(k) is not str: raise ValueError('non-string key')
            k=normalized(k)
            if k in result: raise ValueError('normalized key collision')
            result[k]=normalized(v)
        return result
    raise ValueError('unsupported type (including float)')

def canon(obj):
    return json.dumps(normalized(obj),sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')

def fingerprint(purpose,obj):
    if purpose not in ('evidence','recommendation','override','snapshot'): raise ValueError('invalid purpose')
    return hashlib.sha256(('mapsec-canon-v1:'+purpose+'\0').encode('ascii')+canon(obj)).hexdigest()

def display(n):
    if n is None:return None
    n=Fraction(n); sign='-' if n<0 else ''; n=abs(n)*100
    q,r=divmod(n.numerator,n.denominator); q+=2*r>=n.denominator
    if q==0: sign=''
    return f'{sign}{q//100}.{q%100:02d}'

def classification(n):
    if n is None:return None
    if not 0<=n<=5:raise ValueError('invalid MMI')
    return ('VERY_LOW','LOW','INTERMEDIATE','ADVANCED','HIGH')[min(4,int(n))]

def metrics(rows):
    # Synthetic inputs already validated by caller. Not a production validator.
    A=[r for r in rows if r['scope'] and r['state']!='NA_APPROVED']
    Q=[r for r in A if r['state']=='SCORED']; B=[r for r in Q if r['backed']]
    P=[r for r in Q if r['target_approved']]
    m=Fraction(sum(r['score'] for r in Q),len(Q)) if Q else None
    return dict(MMI=m,MMP=m*20 if m is not None else None,ACI=Fraction(100*len(Q),len(A)) if A else None,EVI=Fraction(100*len(B),len(Q)) if Q else None,MGI=Fraction(sum(max(0,r['target']-r['score']) for r in P),len(P)) if P else None)

def gap_priority(score,target,importance):
    if score is None or target is None:return None,None,None
    gap=max(0,target-score)
    if importance is None:return gap,None,None
    gpi=gap*importance
    return gap,gpi,'NONE' if gpi==0 else 'LOW' if gpi<=3 else 'MEDIUM' if gpi<=7 else 'HIGH'
