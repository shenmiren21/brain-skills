"""Strict regression entry point. Run from a checkout with sh, PyYAML and zstandard."""
from collections import Counter
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evals.host import check as check_host

DEFAULT_PLATFORMS = ('Windows', 'macOS')


def revision():
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()


def clean():
    return not subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=all'])


def acceptable(result, count):
    return (count > 0 and result.testsRun == count and result.wasSuccessful()
            and not result.skipped and not result.expectedFailures)


def check_checkout(expected):
    if os.getenv('GITHUB_ACTIONS') == 'true' and not expected:
        sys.exit('Missing GITHUB_SHA in Actions')
    if expected and (revision() != expected or not clean()):
        sys.exit('Wrong revision or dirty CI checkout')


def case_ids(group):
    for item in group:
        if isinstance(item, unittest.TestSuite):
            yield from case_ids(item)
        else:
            yield item.id()


def check_inventory(required, discovered):
    expected, actual = Counter(required), Counter(discovered)
    duplicates = sorted(key for key, n in (expected | actual).items() if n > 1)
    if not expected or expected != actual or duplicates:
        sys.exit(f'Invalid test inventory: missing {sorted(expected.keys() - actual.keys())}, '
                 f'unlisted {sorted(actual.keys() - expected.keys())}, duplicates {duplicates}')


def check_reports(paths, required=(), required_hosts=()):
    seen = {}
    for raw in paths:
        path = Path(raw)
        try:
            report = json.loads(path.read_text(encoding='utf8'))
            check_host(report)
            if report['revision'] != revision():
                raise ValueError('stale revision')
        except (OSError, ValueError, KeyError, TypeError) as error:
            sys.exit(f'{path.name}: {error}')
        name = report['platform'].strip()
        key = (name.casefold(), report['host'].strip().casefold())
        if key in seen:
            sys.exit(f'Duplicate host report for {name}')
        seen[key] = name
    platforms = {platform for platform, host in seen}
    missing = [name for name in required if name.strip().casefold() not in platforms]
    missing.extend(pair for pair in required_hosts
                   if tuple(pair.strip().casefold().split('/')) not in seen)
    if missing:
        sys.exit(f'Missing host reports: {", ".join(missing)}')
    return seen


def coverage(count, seen):
    names = list(DEFAULT_PLATFORMS)
    known = {name.casefold() for name in names}
    names += sorted({name for name in seen.values() if name.casefold() not in known},
                    key=str.casefold)
    lines = [f'Offline regression: PASS {count}/{count}', 'Test inventory: PASS']
    host = {}
    for name in names:
        passed = any(platform == name.casefold() for platform, client in seen)
        host[name.casefold()] = 'passed' if passed else 'unverified'
        lines.append(f'Host {name}: {"PASS" if passed else "UNVERIFIED"}')
    for platform, client in sorted(seen):
        lines.append(f'Host {platform}/{client}: PASS')
    lines.append('Skill effectiveness: UNVERIFIED')
    return lines, host


class RegressionResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host-report', type=Path, action='append', default=[],
                        help='Supply one report per platform and host')
    parser.add_argument('--require-host', action='append', default=[], metavar='PLATFORM/HOST')
    parser.add_argument('--require-platform', action='append', default=[],
                        help='Require a host report for this platform (repeatable)')
    parser.add_argument('--summary-json', type=Path,
                        help='Write a machine-readable coverage summary')
    args = parser.parse_args()
    reports = [path.resolve() for path in args.host_report]
    os.chdir(ROOT)
    expected = os.getenv('GITHUB_SHA')
    check_checkout(expected)
    loader = unittest.TestLoader()
    suite = loader.discover('tests')
    if loader.errors:
        sys.exit('\n'.join(loader.errors))
    required = Path('tests/required.txt').read_text(encoding='utf8').split()
    check_inventory(required, case_ids(suite))
    count = suite.countTestCases()
    result = unittest.TextTestRunner(verbosity=2, resultclass=RegressionResult).run(suite)
    if not acceptable(result, count):
        sys.exit('Incomplete or failed regression run')
    check_inventory(required, result.passed)
    seen = check_reports(reports, args.require_platform, args.require_host)
    check_checkout(expected)
    lines, host = coverage(count, seen)
    for line in lines:
        print(line)
    if args.summary_json:
        summary = {
            'revision': expected or revision(),
            'offline': {'status': 'passed', 'executed': count, 'required': len(required)},
            'inventory': 'passed',
            'host': host,
            'verified_hosts': [f'{platform}/{client}' for platform, client in sorted(seen)],
            'effectiveness': 'unverified',
        }
        args.summary_json.write_text(json.dumps(summary, indent=2) + '\n', encoding='utf8')
    print(f'PASS {count} tests, {expected or "local working tree"}')


if __name__ == '__main__':
    main()
