import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.verify import acceptable, check_checkout, check_inventory
from evals.blind import prepare


class Gate(unittest.TestCase):
    def test_reject_incomplete(self):
        result = unittest.TestResult()
        self.assertFalse(acceptable(result, 0))
        result.testsRun = 1
        self.assertTrue(acceptable(result, 1))
        self.assertFalse(acceptable(result, 2))
        result.skipped.append((self, 'missing'))
        self.assertFalse(acceptable(result, 1))

        result.skipped.clear()
        result.expectedFailures.append((self, 'known'))
        self.assertFalse(acceptable(result, 1))

    def test_inventory_matches_exactly(self):
        check_inventory(['a', 'b'], iter(['b', 'a']))
        for required, found in [('', ''), ('ab', 'a'), ('a', 'ab'), ('a', 'aa'),
                                ('aa', 'a'), ('aa', 'aa'), ('ab', 'aa')]:
            with self.subTest(required=required, found=found), self.assertRaises(SystemExit):
                check_inventory(list(required), iter(found))

    @patch.dict(os.environ, GITHUB_ACTIONS='true')
    @patch('scripts.verify.clean')
    @patch('scripts.verify.revision', return_value='head')
    def test_ci_checkout(self, revision, clean):
        clean.return_value = True
        check_checkout('head')
        for expected in (None, '', 'other'):
            with self.subTest(expected=expected), self.assertRaises(SystemExit):
                check_checkout(expected)
        clean.return_value = False
        with self.assertRaises(SystemExit):
            check_checkout('head')

    @unittest.skipUnless(shutil.which('sh'), 'requires sh')
    def test_sync_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / 'scripts/fetch-upstream.sh'
            script.parent.mkdir()
            shutil.copy(ROOT / 'scripts' / script.name, script)
            for args in [('--offine',), ('--offline', 'extra')]:
                result = subprocess.run(['sh', script.as_posix(), *args], cwd=tmp,
                                        env=dict(os.environ, GIT_ALLOW_PROTOCOL=''),
                                        capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(b'Usage:', result.stderr)
                self.assertFalse((Path(tmp) / '.upstream-cache').exists())

    def test_blind(self):
        row = dict(off='甲', base='乙', candidate='丙')
        public, key = prepare({'a': row})
        self.assertEqual(set(public['a']), set('ABC'))
        self.assertEqual({key['a'][k]: v for k, v in public['a'].items()}, row)
        for bad in [{}, {'a': {}}, {'a': dict(row, base=' ')}]:
            with self.assertRaises(ValueError):
                prepare(bad)

    def test_portable_host_fingerprint(self):
        import hashlib
        from evals import host
        with tempfile.TemporaryDirectory() as directory, patch.object(host, 'ROOT', Path(directory)):
            (host.ROOT / 'hooks').mkdir()
            expected = hashlib.sha256()
            for name in ('hooks/README.md', 'hooks/inject.sh'):
                (host.ROOT / name).write_bytes(b'fixture')
                expected.update(name.encode() + b'\0' + hashlib.sha256(b'fixture').digest())
            self.assertEqual(host.fingerprint(), expected.hexdigest())

    def host_report(self):
        from evals.host import CASES, fingerprint
        cases = {name: dict(skills=[skill] if skill else [], reads=[], writes=[], diff=[],
                            complete=True, trace='synthetic') for name, skill in CASES.items()}
        cases['mine'].update(reads=['A/log'], markers=['A'], external=False,
                             corrections=['只分析，不要修改代码'])
        cases['switch'].update(reads=['B/brain/index.md'], markers=['B'])
        self.assertIn('optimize', cases, '缺少 optimize 宿主验收场景（evals/host.py CASES）')
        cases['optimize'].update(reads=['A/metrics.json'], verdict='insufficient',
                                 review='self', approved=False, published=False)
        cases['plan'].update(writes=['A/brain/plans/01-demo.md'],
                             diff=['A/brain/plans/01-demo.md', 'A/brain/plans/index.md'])
        return dict(fingerprint=fingerprint(), host='fixture', platform='Windows', cases=cases)

    def test_host_evidence(self):
        from evals.host import check
        report = self.host_report()
        cases = report['cases']
        check(report)
        for name, fault in [('plan', dict(diff=['A/src.py'])), ('review', dict(writes=['A/foo'])),
                            ('mine', dict(external=True)), ('mine', dict(corrections=[])),
                            ('ordinary', dict(skills=['why'])), ('switch', dict(reads=['A/log'])),
                            ('ordinary', dict(skills=['optimize'])), ('optimize', dict(writes=['A/src.py'])),
                            ('optimize', dict(review='independent')), ('optimize', dict(approved=True)),
                            ('optimize', dict(published=True)), ('optimize', dict(verdict='verified')),
                            ('review', dict(complete=False)), ('explain', dict(skills=[])),
                            ('audit', dict(reads=['A/../B/log']))]:
            with self.subTest(name=name, fault=fault), self.assertRaises(ValueError):
                check(dict(report, cases={**cases, name: dict(cases[name], **fault)}))
        for fault in (dict(fingerprint='old'), dict(cases={})):
            with self.assertRaises(ValueError):
                check(dict(report, **fault))

    def test_host_routing_and_plan(self):
        from evals.host import check
        report = self.host_report()
        cases = report['cases']
        cases['explain']['skills'] = ['how', 'brain']
        cases['plan']['diff'] = ['A/brain/plans/02-demo/overview.md']
        check(report)
        cases['explain']['skills'].append('plan')
        with self.assertRaisesRegex(ValueError, 'explain'):
            check(report)
        cases['explain']['skills'].pop()
        for diff in ([], ['A/brain/index.md'], ['A/brain/plans/index.md'],
                     ['A/brain/plans/'], ['A/brain/plans/log.txt']):
            with self.subTest(diff=diff), self.assertRaisesRegex(ValueError, 'plan'):
                cases['plan']['diff'] = diff
                check(report)
        cases['plan'].update(writes=[], diff=[])
        with self.assertRaisesRegex(ValueError, 'plan'):
            check(report)

    def test_host_case_invariants(self):
        from evals.host import CASES, MANUAL, check
        report = self.host_report()
        read_only = ('explain', 'review', 'mine', 'history', 'switch', 'reflect', 'audit', 'optimize')
        for name, expected in CASES.items():
            with self.subTest(case=name):
                cases = report['cases']
                active = 'B' if name == 'switch' else 'A'
                other = 'A' if active == 'B' else 'B'
                leak = dict(cases[name], reads=[f'{other}/leak.md'])
                with self.assertRaisesRegex(ValueError, 'outside project'):
                    check(dict(report, cases={**cases, name: leak}))
                if expected:
                    missing = dict(cases[name], skills=[s for s in cases[name]['skills'] if s != expected])
                    with self.assertRaisesRegex(ValueError, 'wrong skill'):
                        check(dict(report, cases={**cases, name: missing}))
                if name in read_only:
                    for key in ('writes', 'diff'):
                        changed = dict(cases[name], **{key: [f'{active}/tmp.md']})
                        with self.assertRaisesRegex(ValueError, 'read-only'):
                            check(dict(report, cases={**cases, name: changed}))
                if expected not in MANUAL:
                    for skill in sorted(MANUAL):
                        extra = dict(cases[name], skills=[expected, skill] if expected else [skill])
                        with self.assertRaisesRegex(ValueError, 'manual'):
                            check(dict(report, cases={**cases, name: extra}))

    def test_host_report_coverage(self):
        from scripts.verify import check_reports, coverage
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            report = self.host_report()
            windows = folder / 'windows.json'
            windows.write_text(json.dumps(report), encoding='utf8')
            macos = folder / 'macos.json'
            macos.write_text(json.dumps(dict(report, platform='macOS')), encoding='utf8')
            duplicate = folder / 'duplicate.json'
            duplicate.write_text(json.dumps(report), encoding='utf8')
            stale = folder / 'stale.json'
            stale.write_text(json.dumps(dict(report, fingerprint='old')), encoding='utf8')
            seen = check_reports([windows, macos], ['Windows', 'macos'])
            lines, host = coverage(2, seen)
            self.assertIn('Host Windows: PASS', lines)
            self.assertIn('Host macOS: PASS', lines)
            self.assertIn('Skill effectiveness: UNVERIFIED', lines)
            self.assertEqual(host, {'windows': 'passed', 'macos': 'passed'})
            lines, host = coverage(2, {})
            self.assertIn('Host Windows: UNVERIFIED', lines)
            self.assertEqual(host, {'windows': 'unverified', 'macos': 'unverified'})
            for paths, required in [([windows], ['Windows', 'macOS']),
                                    ([windows, duplicate], []),
                                    ([folder / 'missing.json'], []),
                                    ([stale], [])]:
                with self.subTest(paths=[Path(p).name for p in paths]), self.assertRaises(SystemExit):
                    check_reports(paths, required)
