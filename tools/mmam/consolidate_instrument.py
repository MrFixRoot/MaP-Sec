"""Strict consolidation; no silent repairs, no fabricated rubrics, no publication."""
import argparse, hashlib, json, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from validate_instrument import load, validate, catalog, ROOT
BATCHES=['CALIBRATION-01','GOVERN-02','IDENTIFY-03','PROTECT-04','DETECT-05','RESPOND-06','RECOVER-07']
NAMES={b:f'mmam-instrument-{b.lower()}.json' for b in BATCHES}

def digest(data):return hashlib.sha256(data).hexdigest()
def encode(obj):return (json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf-8')
def write(p,obj):p.write_bytes(encode(obj))

def consolidate(source,out):
    source=Path(source);out=Path(out)
    # Require a fresh output location to avoid stale files looking like a successful run.
    if out.exists():raise ValueError('Output directory must not exist; use a fresh path.')
    if out.resolve()==source.resolve():raise ValueError('Input and output must differ.')
    errors=[]; inputs=[]; rubrics=[]; provenance={}; base=None
    for batch,name in NAMES.items():
        p=source/name
        if not p.is_file():errors.append(f'MISSING_FILE {name}');inputs.append({'batch':batch,'file':name,'status':'MISSING'});continue
        try:
            raw=p.read_bytes();obj=load(p)
            if not isinstance(obj,dict) or obj.get('batch')!=batch:raise ValueError('Batch metadata mismatch')
            issues=validate(obj,batch=True)
            if issues:raise ValueError('; '.join(issues))
            # Confirm that bytes did not change while being parsed.
            if raw!=p.read_bytes():raise ValueError('Input changed during read')
            inputs.append({'batch':batch,'file':name,'status':'PASS','sha256':digest(raw),'rubrics':len(obj['rubrics'])})
            base={k:v for k,v in obj.items() if k not in ('batch','rubrics')}
            for r in obj['rubrics']:
                rubrics.append(r);provenance[r['subcategory_code']]=batch
        except (OSError,ValueError) as e:errors.append(f'{name}: {e}');inputs.append({'batch':batch,'file':name,'status':'FAIL'})
    instrument=None
    if not errors:
        bycode={r['subcategory_code']:r for r in rubrics}
        if len(bycode)!=len(rubrics):errors.append('Cross-batch duplicate code')
        else:
            instrument={**base,'rubrics':[bycode[c] for c in catalog() if c in bycode]}
            errors.extend(validate(instrument))
    report={'status':'BLOCKED' if errors else 'PASS','scope':'technical_only','publishable':False,'inputs':inputs,'rubrics_from_valid_batches':len(rubrics),'expected_rubrics':106,'errors':errors,'methodological_validation':'PENDING','database_import_test':'NOT_RUN'}
    out.parent.mkdir(parents=True,exist_ok=True)
    # Stage complete output, then rename as one directory on the same filesystem.
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage=Path(tmp)/'output';stage.mkdir()
        write(stage/'instrument-validation-report.json',report)
        if not errors:
            name='mmam-csf2-instrument-v0.1.0.json';write(stage/name,instrument)
            manifest={'status':'DRAFT','publishable':False,'instrument_version':'0.1.0','schema_version':'0.1.0','inputs':inputs,'provenance':provenance,'artifacts':{n:digest((stage/n).read_bytes()) for n in [name,'instrument-validation-report.json']},'validation_assets':{n:digest((ROOT/n).read_bytes()) for n in ['mmam-batch.schema.json','mmam-instrument.schema.json','expected-csf2-catalog.json','validate_instrument.py','consolidate_instrument.py']}}
            write(stage/'instrument-manifest.json',manifest)
        stage.rename(out)
    return report

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    try:report=consolidate(a.input,a.output)
    except (OSError,ValueError) as e:print(str(e),file=sys.stderr);return 2
    print(json.dumps(report,ensure_ascii=False,indent=2));return 1 if report['errors'] else 0
if __name__=='__main__':sys.exit(main())
