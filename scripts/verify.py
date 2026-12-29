"""Strict regression entry point. Run from a checkout with sh and PyYAML."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def revision():
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()


def clean():
    return not subprocess.check_output(['git', 'status', '--porcelain'])


def acceptable(result, count):
    return (count > 0 and result.testsRun == count and result.wasSuccessful()
            and not result.skipped and not result.expectedFailures)


def main():
    os.chdir(ROOT)
    expected = os.getenv('GITHUB_SHA')
    if expected and (revision() != expected or not clean()):
        sys.exit('Wrong revision or dirty CI checkout')
    suite = unittest.defaultTestLoader.discover('tests')
    count = suite.countTestCases()
    ids = set()

    def collect(group):
        for item in group:
            if isinstance(item, unittest.TestSuite):
                collect(item)
            else:
                ids.add(item.id())

    collect(suite)
    required = set(Path('tests/required.txt').read_text(encoding='utf8').split())
    if not required or required - ids:
        sys.exit(f'Invalid test inventory, missing {sorted(required - ids)}')
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not acceptable(result, count):
        sys.exit('Incomplete or failed regression run')
    if expected and (revision() != expected or not clean()):
        sys.exit('Checkout changed during CI')
    print(f'PASS {count} tests, {expected or "local working tree"}')


if __name__ == '__main__':
    main()
