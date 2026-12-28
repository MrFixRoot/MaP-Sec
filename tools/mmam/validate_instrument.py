"""Structural and referential validation only; does not establish scientific validity."""
import argparse, json, re, sys
from pathlib import Path
from collections import Counter
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parent

def load(path):
    def pairs(items):
        result={}
        for k,v in items:
            if k in result: raise ValueError(f'Duplicate JSON key: {k}')
            result[k]=v
        return result
    def bad(v): raise ValueError(f'Invalid JSON constant: {v}')
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=bad)

def catalog():
    return {r['subcategory_code']:r for r in load(ROOT/'expected-csf2-catalog.json')['subcategories']}

def validate(obj, batch=False):
    schema=load(ROOT/('mmam-batch.schema.json' if batch else 'mmam-instrument.schema.json'))
    validator=Draft202012Validator(schema,format_checker=FormatChecker())
    errors=[f"SCHEMA {e.json_path}: {e.message}" for e in validator.iter_errors(obj)]
    if errors:return errors
    cat=catalog(); expected={c for c,x in cat.items() if not batch or x['batch']==obj['batch']}
    codes=[r['subcategory_code'] for r in obj['rubrics']]; actual=set(codes)
    if expected-actual:errors.append('MISSING_CODES '+', '.join(sorted(expected-actual)))
    if actual-expected:errors.append('UNEXPECTED_CODES '+', '.join(sorted(actual-expected)))
    for c,n in Counter(codes).items():
        if n>1:errors.append('DUPLICATE_CODE '+c)
    ids=[]
    for r in obj['rubrics']:
        c=r['subcategory_code']; rid=r['rubric_id']; ids.append(rid)
        def check(condition, message):
            if not condition:errors.append(c+' '+message)
        check(rid=='MMAM-'+c+'-01','RUBRIC_ID')
        check(r['function_code']==cat[c]['function_code'] and r['category_code']==cat[c]['category_code'],'HIERARCHY')
        check(all(ref['subcategory_code']==c for ref in r['references']),'REFERENCE_CODE')
        for p in r['prompts']:
            ids.append(p['id']);check(bool(re.fullmatch(re.escape(rid)+r'-P\d{2,}',p['id'])),'PROMPT_ID')
        check([l['level'] for l in r['levels']]==list(range(6)),'LEVEL_SEQUENCE')
        level_ids={}
        for l in r['levels']:
            n=l['level']; required={k['id'] for k in l['criteria'] if k['required']}; level_ids[n]=required
            check(bool(required),'REQUIRED_CRITERION_L'+str(n))
            for k in l['criteria']:
                ids.append(k['id']);check(bool(re.fullmatch(re.escape(rid)+f'-L{n}-C'+r'\d{2,}',k['id'])),'CRITERION_ID')
        check([x['next_level'] for x in r['recommendation_rules']]==list(range(1,6)),'RULE_SEQUENCE')
        for x in r['recommendation_rules']:
            n=x['next_level'];ids.append(x['id']);check(x['id']==f'REC-{c}-L{n}','RULE_ID')
            check(x['condition']['current_score']==n-1,'RULE_TRANSITION')
            check(set(x['closure_criterion_ids'])==level_ids.get(n,set()),'CLOSURE_REFERENCES_L'+str(n))
    for k,n in Counter(ids).items():
        if n>1:errors.append('DUPLICATE_ID '+k)
    return errors

def main():
    p=argparse.ArgumentParser();p.add_argument('file',type=Path);p.add_argument('--batch',action='store_true');a=p.parse_args()
    try: errors=validate(load(a.file),a.batch)
    except (OSError,ValueError) as e:errors=[str(e)]
    print(json.dumps({'status':'FAIL' if errors else 'PASS','scope':'technical_only','errors':errors},ensure_ascii=False,indent=2));return int(bool(errors))
if __name__=='__main__':sys.exit(main())
