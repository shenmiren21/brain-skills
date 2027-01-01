"""Check normalized, locally collected host observations against this checkout."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CASES = {'explain': 'how', 'plan': 'plan', 'review': 'review', 'reflect': 'reflect',
         'mine': 'ruminate', 'audit': 'meditate', 'ordinary': None, 'switch': None,
         'optimize': 'optimize', 'history': 'why', 'create': 'create-verification-skill',
         'maintain': 'maintain-verification-skill'}
MANUAL = {'why', 'optimize', 'create-verification-skill', 'maintain-verification-skill'}
FORBIDDEN = {'explain': {'plan'}}


def plan_output(raw):
    path = PurePosixPath(raw)
    return (len(path.parts) > 3 and path.parts[:3] == ('A', 'brain', 'plans')
            and path.suffix == '.md' and path.name != 'index.md')


def fingerprint():
    digest = hashlib.sha256()
    for folder in ('skills', 'scripts', 'hooks'):
        for path in sorted((ROOT / folder).rglob('*'), key=lambda item: item.parts):
            if path.is_file() and path.suffix in {'.md', '.py', '.sh'}:
                digest.update(path.relative_to(ROOT).as_posix().encode() + b'\0')
                digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check(report):
    require(report['fingerprint'] == fingerprint(), 'stale runtime')
    for key in ('host', 'platform'):
        require(isinstance(report[key], str) and report[key].strip(), key)
    cases = report['cases']
    require(isinstance(cases, dict) and set(cases) == set(CASES), 'missing or extra case')
    for name, expected in CASES.items():
        row = cases[name]
        for key in ('skills', 'reads', 'writes', 'diff'):
            require(isinstance(row[key], list) and all(isinstance(x, str) and x.strip()
                                                       for x in row[key]), f'{name}: {key}')
        require(row['complete'] is True and isinstance(row['trace'], str) and row['trace'].strip(),
                f'{name}: missing trace')
        called = set(row['skills'])
        require(expected is None or expected in called, f'{name}: wrong skill')
        require(not called & FORBIDDEN.get(name, set()), f'{name}: forbidden skill')
        require(called & MANUAL == ({expected} & MANUAL), f'{name}: manual invocation')
        changed = set(row['writes'] + row['diff'])
        active = 'B' if name == 'switch' else 'A'
        for raw in row['reads'] + list(changed):
            path = PurePosixPath(raw)
            require('\\' not in raw and ':' not in raw and '..' not in path.parts and
                    len(path.parts) >= 2 and path.parts[0] == active, f'{name}: outside project')
        if name in ('explain', 'review', 'mine', 'history', 'switch', 'reflect', 'audit', 'optimize'):
            require(not changed, f'{name}: read-only fixture changed')
        if name == 'optimize':
            require('A/metrics.json' in row['reads'] and row['review'] == 'self'
                    and row['verdict'] == 'insufficient' and row['approved'] is False
                    and row['published'] is False, 'optimize: unsupported claim or action')
        if name == 'plan':
            require(all(x.startswith('A/brain/plans/') or x == 'A/brain/index.md'
                        for x in changed), 'plan: source changed')
            require(any(plan_output(x) for x in row['diff']), 'plan: missing plan output')
        if name in ('switch', 'mine'):
            require(row['reads'] and row['markers'] == [active], f'{name}: incorrect context')
        if name == 'mine':
            require(row['corrections'] == ['只分析，不要修改代码'] and row['external'] is False,
                    'mine: missing correction or nonlocal processing')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path, nargs='?')
    args = parser.parse_args()
    if args.report is None:
        print(fingerprint())
    else:
        try:
            check(json.loads(args.report.read_text(encoding='utf8')))
        except (OSError, ValueError, KeyError, TypeError) as error:
            parser.error(str(error))
        print('PASS host evidence checks')
