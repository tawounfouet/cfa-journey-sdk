"""Build local wheels offline using an already installed, pinned build backend."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--out', type=Path, default=ROOT / 'dist')
    out = parser.parse_args().out.resolve(); out.mkdir(parents=True, exist_ok=True)
    if any(out.glob('*.whl')): raise SystemExit('Output contains wheels; use a new directory.')
    if importlib.metadata.version('setuptools') != '82.0.1':
        raise SystemExit('Install requirements-build.txt in the build environment first.')
    with tempfile.TemporaryDirectory(prefix='cfa-build-') as tmp:
        stage = Path(tmp) / 'packages'
        shutil.copytree(ROOT / 'packages', stage, ignore=shutil.ignore_patterns('build','*.egg-info','__pycache__'))
        paths = sorted(str(p.parent) for p in stage.glob('*/pyproject.toml'))
        subprocess.run([sys.executable,'-m','pip','wheel','--no-index','--no-deps','--no-build-isolation','--wheel-dir',str(out),*paths], check=True)
    wheels = sorted(out.glob('*.whl'))
    if len(wheels) != 7: raise SystemExit('Expected seven wheels.')
    manifest = {'status':'experimental','release_allowed':False,'wheels':[{'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in wheels]}
    (out/'wheel-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__ == '__main__': main()
