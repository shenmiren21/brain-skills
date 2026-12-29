"""Strict regression entry point. Run from a checkout with sh and PyYAML."""
from collections import Counter
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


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


class RegressionResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())


def main():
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
    check_checkout(expected)
    print(f'PASS {count} tests, {expected or "local working tree"}')


if __name__ == '__main__':
    main()
