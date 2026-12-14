"""Reproduce scaffold checks and generate a non-promotable evidence manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--wheels',type=Path,default=ROOT/'dist');p.add_argument('--with-schema',action='store_true');a=p.parse_args()
    out=a.output.resolve();wheels=a.wheels.resolve()
    if not out.is_relative_to(ROOT) or not wheels.is_relative_to(ROOT):raise SystemExit('Output and wheels must be inside the workspace for portable evidence paths.')
    if out.exists() and any(out.iterdir()):raise SystemExit('Output must be new or empty.')
    out.mkdir(parents=True,exist_ok=True);runs=[]
    def run(case,command):
        start=now();r=subprocess.run(command,cwd=ROOT,capture_output=True,text=True);end=now();log=out/(case+'.log');log.write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');runs.append({'case_id':case,'status':'pass' if r.returncode==0 else 'fail','command':command,'exit_code':r.returncode,'started_at':start,'ended_at':end,'log_refs':[log.relative_to(ROOT).as_posix()]}); print(case,r.returncode)
    py=sys.executable
    run('SCF-ARCH',[py,'tools/check_architecture.py','--output',str(out/'import-graph.json')])
    run('SCF-ARCH-TESTS',[py,'-m','unittest','discover','-s','tests/architecture','-v'])
    run('SCF-CONTRACT-TESTS',[py,'-m','unittest','discover','-s','tests/contract','-v'])
    run('SCF-REFERENCES',[py,'tools/run_reference_campaigns.py','--output',str(out/'reference-results.json')])
    run('SCF-INSTALL',[py,'tools/smoke_install.py','--wheels',str(wheels)])
    if a.with_schema:run('SCF-SCHEMA',[py,'tools/check_evidence_schema.py'])
    else:runs.append({'case_id':'SCF-SCHEMA','status':'not_run','command':[py,'tools/check_evidence_schema.py'],'exit_code':None,'started_at':None,'ended_at':None,'log_refs':[]})
    paths=sorted(set(list(out.glob('*'))+list(wheels.glob('*.whl'))+[wheels/'wheel-manifest.json',ROOT/'uv.lock',ROOT/'contracts/vs001.json',ROOT/'contracts/evidence-manifest.schema.json']))
    artifacts=[{'path':x.relative_to(ROOT).as_posix(),'sha256':sha(x),'bytes':x.stat().st_size,'visibility':'restricted'} for x in paths if x.is_file()]
    m={'schema_version':'1.0.0','run_id':out.name,'scope_id':'SDK-SCAFFOLD-0.1.0','track':'experimental','commit':None,'artifact_sha256':None,'source_snapshots':[{'id':'SYNTH-DEMO-001','sha256':sha(ROOT/'packages/cfa_knowledge/src/cfa_knowledge/data/demo.json'),'rights_status':'synthetic'}], 'environment':{'python':platform.python_version(),'os':platform.system(),'architecture':platform.machine(),'lock_sha256':sha(ROOT/'uv.lock')},'test_runs':runs,'gate_decisions':[{'gate_id':f'G{i}','status':'pending','scope_id':'SDK-SCAFFOLD-0.1.0','reviewer':None,'evidence_refs':[]} for i in range(7)],'artifacts':artifacts,'reviewer':None,'release_allowed':False,'mastery_attested':False}
    target=out/'evidence-manifest.json';target.write_text(json.dumps(m,indent=2,allow_nan=False)+'\n')
    print('Manifest:',target.relative_to(ROOT));print('release_allowed=false')
    raise SystemExit(any(r['status']=='fail' for r in runs))

if __name__=='__main__':main()
