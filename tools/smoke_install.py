"""Install the seven wheels offline and test from outside the source checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import venv

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--wheels',type=Path,default=ROOT/'dist'); args=parser.parse_args()
    wheel_dir=args.wheels.resolve(); manifest=json.loads((wheel_dir/'wheel-manifest.json').read_text())
    expected={x['path']:x['sha256'] for x in manifest['wheels']}
    wheels=sorted(wheel_dir.glob('*.whl'))
    if len(wheels)!=7 or {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in wheels}!=expected:
        raise SystemExit('Wheel manifest mismatch')
    env=os.environ.copy(); env.pop('PYTHONPATH',None); env.pop('PYTHONHOME',None); env['PIP_NO_INDEX']='1'; env['PIP_DISABLE_PIP_VERSION_CHECK']='1'
    with tempfile.TemporaryDirectory(prefix='cfa-install-') as tmp:
        base=Path(tmp); envdir=base/'venv';venv.EnvBuilder(with_pip=True).create(envdir)
        py=envdir/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        def run(*args): subprocess.run([str(py),'-I',*args],cwd=base,env=env,check=True)
        # First test the core on its own; no curriculum or scientific dependency.
        core = next(p for p in wheels if p.name.startswith('cfa_journey_financial_core-'))
        run('-m','pip','install','--no-index',str(core))
        run('-c', "import importlib.metadata as m, importlib.util as u; from financial_core.math.returns import holding_period_return; from financial_core.math.tvm import present_value; names={d.metadata['Name'].lower() for d in m.distributions()}; assert names-{'pip','setuptools','wheel'}=={'cfa-journey-financial-core'}; assert all(u.find_spec(n) is None for n in ('cfa_level1','numpy','pandas','django','sklearn')); print('PASS: core-only installed and imports available (stubs)')")
        run('-m','pip','check')
        run('-m','pip','install','--no-index','--find-links',str(wheel_dir),*(str(p) for p in wheels))
        run('-m','pip','check')
        run('-m','unittest','discover','-s',str(ROOT/'tests/smoke'),'-v')
        run('-m','pip','list','--format=json')

if __name__=='__main__':main()
