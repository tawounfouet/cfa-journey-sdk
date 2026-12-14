"""Static check of declared package edges and ordinary Python imports.
Dynamic imports and runtime access control need separate integration tests.
"""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]
PATHWAYS = {'portfolio_management', 'private_markets', 'private_wealth'}


def import_targets(source: str, package: str) -> set[str]:
    targets = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            targets.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            name = node.module or ''
            if node.level:
                name = importlib.util.resolve_name('.' * node.level + name, package)
            if name:
                targets.add(name)
                targets.update(name + '.' + a.name for a in node.names if a.name != '*')
    return targets


def pathway(name: str) -> str | None:
    parts = name.split('.')
    return parts[2] if len(parts) >= 3 and parts[:2] == ['cfa_level3', 'pathways'] and parts[2] in PATHWAYS else None


def violations_for(source: str, module: str, package: str, allowed: dict[str, set[str]]) -> list[str]:
    consumer = module.split('.')[0]
    errors = []
    for target in sorted(import_targets(source, package)):
        provider = target.split('.')[0]
        if provider in allowed and provider != consumer and provider not in allowed[consumer]:
            errors.append(f'{module}: forbidden import {target}')
        if pathway(module) and pathway(target) and pathway(module) != pathway(target):
            errors.append(f'{module}: cross-pathway import {target}')
    return errors


def inspect(root: Path = ROOT) -> dict:
    boundaries = json.loads((root / 'contracts/package-boundaries.json').read_text())
    allowed = {p['import']: set(p['depends_on']) for p in boundaries}
    dist = {p['import']: p['distribution'] for p in boundaries}
    errors, edges = [], []
    discovered = {p.parent.name for p in (root / 'packages').glob('*/pyproject.toml')}
    if discovered != set(allowed):
        errors.append('Package set does not match policy')
    count = 0
    for name in sorted(allowed):
        folder = root / 'packages' / name
        project = tomllib.loads((folder / 'pyproject.toml').read_text())['project']
        expected = {dist[d] + '==0.1.0' for d in allowed[name]}
        if project['name'] != dist[name] or set(project['dependencies']) != expected:
            errors.append(f'{name}: distribution metadata differs from policy')
        edges.extend({'consumer': name, 'provider': d} for d in sorted(allowed[name]))
        for path in sorted((folder / 'src').rglob('*.py')):
            count += 1
            parts = path.relative_to(folder / 'src').with_suffix('').parts
            module = '.'.join(parts[:-1] if parts[-1] == '__init__' else parts)
            package = module if path.name == '__init__.py' else module.rpartition('.')[0]
            errors.extend(violations_for(path.read_text(encoding='utf-8'), module, package, allowed))
    pending = {n: set(ds) for n, ds in allowed.items()}
    order = []
    while pending:
        ready = sorted(n for n, ds in pending.items() if not ds)
        if not ready:
            errors.append('Dependency cycle or unknown target'); break
        order.extend(ready)
        for n in ready: del pending[n]
        for ds in pending.values(): ds.difference_update(ready)
    return {'status': 'pass' if not errors else 'fail', 'packages': len(allowed), 'declared_edges': edges,
            'source_files_scanned': count, 'topological_order': order, 'violations': errors,
            'scope': 'static ordinary imports and declared runtime metadata only'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path)
    args = parser.parse_args(); result = inspect(); output = json.dumps(result, indent=2)
    if args.output: args.output.write_text(output + '\n', encoding='utf-8')
    print(output); raise SystemExit(result['status'] != 'pass')
