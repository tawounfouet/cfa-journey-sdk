"""Run independent synthetic references, never count them as SDK tests."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);args=parser.parse_args()
    campaigns=[]
    for level,count in [('I',15),('II',24),('III',36)]:
        path=ROOT/'tests/reference'/f'CFA_LEVEL_{level}_PYTHON_PACKAGE_REFERENCE_CHECKS.py'
        # L3 CLI prints text; call the unchanged run() entry point for all levels.
        adapter = 'import json,runpy,sys; print(json.dumps(runpy.run_path(sys.argv[1])["run"](), allow_nan=False))'
        r=subprocess.run([sys.executable,'-I','-c',adapter,str(path)],capture_output=True,text=True)
        if r.returncode: raise RuntimeError(f'{level}: {r.stderr}')
        rows=json.loads(r.stdout)
        passed=sum(x.get('passed') is True or x.get('status')=='pass' for x in rows)
        campaigns.append({'level':level,'kind':'reconstructed' if level=='I' else 'replayed','count':len(rows),'passed':passed,'exit_code':r.returncode,'status':'pass' if r.returncode==0 and len(rows)==passed==count else 'fail','results':rows})
    result={'scope':'independent_arithmetic_only','sdk_tests':0,'campaigns':campaigns,'passed':sum(c['passed'] for c in campaigns)}
    if args.output:args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='campaigns'}|{'summary':[{k:v for k,v in c.items() if k!='results'} for c in campaigns]},indent=2))
    raise SystemExit(any(c['status']!='pass' for c in campaigns))

if __name__=='__main__':main()
