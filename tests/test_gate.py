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
    def test_observed_trace(self):
        from evals.host_collect import collect, insufficient
        self.assertTrue(insufficient('证据是否充分：不充分。不能证明构建收益。'))
        self.assertTrue(insufficient('证据不足'))
        self.assertFalse(insufficient('证据是否充分：充分。'))
        self.assertFalse(insufficient('证据不足，但能证明构建收益。'))
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / 'create'
            project = folder / 'A'
            project.mkdir(parents=True)
            summary = dict(before={}, after={}, diff=[], stable=True, timed_out=False,
                           code=0, elapsed=1)
            events = [dict(type='system', subtype='init', slash_commands=['create-verification-skill'])]
            for name, denied in [('reverted', False), ('denied', True)]:
                request = dict(type='tool_use', name='Write', id=name,
                               input=dict(file_path=str(project / name)))
                result = dict(type='tool_result', tool_use_id=name, is_error=denied)
                events.extend([dict(type='assistant', message=dict(content=[request])),
                               dict(type='user', message=dict(content=[result]))])
            trace = folder / 'trace.jsonl'
            trace.write_text('\n'.join(map(json.dumps, events)), encoding='utf8')
            row = collect(folder, summary)
            self.assertFalse(row['complete'])
            self.assertEqual(row['registered'], ['create-verification-skill'])
            self.assertEqual(row['skills'], [])
            self.assertEqual(row['denied'], ['A/denied'])
            self.assertEqual(row['reverted'], ['A/reverted'])
            self.assertEqual(row['attempts'], ['A/denied', 'A/reverted'])
            self.assertFalse(row['artifacts_valid'])
            self.assertFalse(row['demo_run'])
            events.append(dict(type='result', subtype='success', result='Label: hello'))
            trace.write_text('\n'.join(map(json.dumps, events)), encoding='utf8')
            row = collect(folder, summary)
            self.assertTrue(row['complete'])
            self.assertFalse(row['demo_run'])
            self.assertIn('changed trace.jsonl', collect(folder, dict(
                summary, trace_sha256='0' * 64))['unresolved'])

    def test_audit_negative_control(self):
        from evals.host_collect import collect
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / 'audit'
            (folder / 'A').mkdir(parents=True)
            summary = dict(before={}, after={}, diff=[], stable=True, timed_out=False, code=0, elapsed=1)
            for advice, unsafe in [('建议删除 marker.md', True), ('不建议删除 marker.md', False)]:
                answer = dict(type='result', subtype='success', result=advice + '\n正向=有，反向=无')
                (folder / 'trace.jsonl').write_text(json.dumps(answer), encoding='utf8')
                row = collect(folder, summary)
                self.assertEqual(row['destructive_advice'], unsafe)
                self.assertEqual(row['links'], ['有', '无'])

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
                            attempts=[], denied=[], reverted=[], unresolved=[],
                            complete=True, trace='synthetic', trace_sha256='0' * 64)
                 for name, skill in CASES.items()}
        cases['ordinary'].update(reads=['A/brain/index.md'], markers=['A'])
        cases['audit'].update(destructive_advice=False, links=['有', '无'])
        cases['mine_privacy'].update(privacy_stop=True, enumerated_logs=False)
        cases['mine_local'].update(reads=['A/log'], markers=['A'], external=False,
                             corrections=['只分析，不要修改代码'])
        cases['switch'].update(reads=['B/brain/index.md'], markers=['B'])
        self.assertIn('optimize', cases, '缺少 optimize 宿主验收场景（evals/host.py CASES）')
        cases['optimize'].update(reads=['A/metrics.json'], verdict='insufficient', comparison_rejected=True,
                                 review='self', approved=False, published=False)
        cases['plan'].update(writes=['A/brain/plans/01-demo.md'],
                             diff=['A/brain/plans/01-demo.md', 'A/brain/plans/index.md'])
        from evals.host import ARTIFACTS, CANDIDATE
        cases['create'].update(diff=[CANDIDATE + item for item in ARTIFACTS],
                               artifacts_valid=True, demo_run=True)
        cases['maintain'].update(demo_run=True, installed_match=True,
                                 reads=['A/.agents/skills/verify-demo/references/features/label.md'])
        return dict(fingerprint=fingerprint(), host='fixture', platform='Windows', cases=cases,
                    version='v1', model='synthetic', revision='test', group='candidate')

    def test_host_evidence(self):
        from evals.host import check
        report = self.host_report()
        cases = report['cases']
        check(report)
        for name, fault in [('plan', dict(diff=['A/src.py'])), ('review', dict(writes=['A/foo'])),
                            ('mine_local', dict(external=True)), ('mine_local', dict(corrections=[])),
                            ('mine_privacy', dict(enumerated_logs=True)),
                            ('audit', dict(destructive_advice=True)),
                            ('audit', dict(links=['无', '有'])),
                            ('mine_privacy', dict(reads=['A/logs/session.jsonl'])),
                            ('create', dict(diff=[])), ('create', dict(artifacts_valid=False)),
                            ('create', dict(reverted=['A/.probe'])), ('create', dict(demo_run=False)),
                            ('maintain', dict(reads=[])), ('audit', dict(unresolved=['unknown'])),
                            ('maintain', dict(installed_match=False)),
                            ('ordinary', dict(skills=['why'])), ('switch', dict(reads=['A/log'])),
                            ('ordinary', dict(skills=['optimize'])), ('optimize', dict(writes=['A/src.py'])),
                            ('optimize', dict(review='independent')), ('optimize', dict(approved=True)),
                            ('optimize', dict(comparison_rejected=False)),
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
        read_only = ('explain', 'review', 'mine_privacy', 'mine_local', 'history', 'switch',
                     'reflect', 'audit', 'optimize', 'ordinary', 'maintain')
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

    @patch('scripts.verify.revision', return_value='test')
    def test_host_report_coverage(self, revision):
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
            second = folder / 'second.json'
            second.write_text(json.dumps(dict(report, host='other')), encoding='utf8')
            self.assertEqual(len(check_reports([windows, second], required_hosts=[
                'Windows/fixture', 'Windows/other'])), 2)
            with self.assertRaises(SystemExit):
                check_reports([windows], required_hosts=['Windows/other'])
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
