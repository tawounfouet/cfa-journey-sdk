"""Fail-closed experimental artifact integrity check, not an authorization service."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def verify(manifest, root):
    if manifest.get('track')!='experimental' or manifest.get('release_allowed') is not False or manifest.get('mastery_attested') is not False:
        raise ValueError('Scaffold cannot authorize qualification or mastery')
    root=root.resolve(); seen=set()
    for entry in manifest['artifacts']:
        name=entry['path']; path=(root/name).resolve()
        if Path(name).is_absolute() or not path.is_relative_to(root) or path in seen or '..' in Path(name).parts or '\\' in name:
            raise ValueError('Invalid or duplicate artifact path')
        seen.add(path)
        if not path.is_file() or path.stat().st_size!=entry['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256']:
            raise ValueError(f'Artifact mismatch: {name}')
    return len(seen)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('manifest',type=Path);parser.add_argument('--root',type=Path,default=ROOT);args=parser.parse_args()
    print('Verified experimental artifacts:',verify(json.loads(args.manifest.read_text()),args.root))
