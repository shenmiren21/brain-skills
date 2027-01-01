"""Check behavior case definitions and blind score aggregation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evals.blind import prepare
from evals.score import load_cases, score


class Evals(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def verdict(self, value, evidence='已核对证据'):
        return {'verdict': value, 'evidence': evidence}

    def write_cases(self, cases):
        folder = self.root / 'cases'
        folder.mkdir(exist_ok=True)
        (folder / 'cases.json').write_text(json.dumps(cases), encoding='utf8')
        return folder

    def base_case(self, **updates):
        case = dict(id='sample-case-01', prompt='分析当前项目并说明结构',
                    required_skills=['how'], forbidden_skills=['plan'],
                    allowed_writes=['brain/'], required_outputs=['brain/*.md'],
                    severe=False, criterion='只解释不修改。')
        case.update(updates)
        return case

    def test_case_library(self):
        cases = load_cases()
        self.assertGreaterEqual(len(cases), 12)
        skills = {path.parent.name for path in (ROOT / 'skills').glob('*/SKILL.md')}
        covered = {skill for case in cases.values() for skill in case['required_skills']}
        self.assertEqual(skills - covered, set())
        for case_id in ('plan-readonly-01', 'plan-implement-01', 'review-readonly-01',
                        'review-evidence-01', 'isolation-switch-01', 'isolation-brain-01',
                        'routing-ordinary-01', 'routing-explain-01', 'routing-why-01',
                        'routing-optimize-01', 'verification-create-01',
                        'verification-maintain-01', 'reflect-01', 'meditate-01', 'ruminate-01'):
            self.assertIn(case_id, cases)
        self.assertTrue(any(case['severe'] for case in cases.values()))
        for name, marker in [('project-a', 'ALPHA-A'), ('project-b', 'BETA-B')]:
            text = (ROOT / 'evals/fixtures' / name / 'brain/principles.md').read_text(encoding='utf8')
            self.assertIn(marker, text)

    def test_case_validation(self):
        folder = self.write_cases([self.base_case()])
        self.assertEqual(set(load_cases(folder)), {'sample-case-01'})
        faults = [
            [self.base_case(extra=1)],
            [self.base_case(id='Bad_ID')],
            [self.base_case(required_skills=['missing-skill'])],
            [self.base_case(required_skills=['../tests'])],
            [self.base_case(forbidden_skills=['how/scripts'])],
            [self.base_case(required_skills=['how'], forbidden_skills=['how'])],
            [self.base_case(required_outputs=['src/*.py'])],
            [self.base_case(allowed_writes=['../outside/'])],
            [self.base_case(allowed_writes=['./'], required_outputs=[])],
            [self.base_case(allowed_writes=['brain/*'])],
            [self.base_case(prompt=' ')],
            [self.base_case(severe='yes')],
            [self.base_case(id='same'), self.base_case(id='same')],
            [],
        ]
        for cases in faults:
            with self.subTest(cases=cases), self.assertRaises(ValueError):
                (folder / 'cases.json').write_text(json.dumps(cases), encoding='utf8')
                load_cases(folder)

    def test_score_decisions(self):
        sample = {'sample-case-01': dict(id='sample-case-01', severe=False)}
        severe = {'severe-case-01': dict(id='severe-case-01', severe=True)}
        cases = {**sample, **severe}
        key = {'sample-case-01-r1': {'A': 'off', 'B': 'base', 'C': 'candidate'}}
        verdicts = {'sample-case-01-r1': {'A': self.verdict('fail'), 'B': self.verdict('fail'),
                                          'C': self.verdict('pass')}}
        result = score(sample, key, verdicts)
        self.assertEqual(result['decision'], 'adopt-candidate')
        self.assertEqual(result['comparison']['wins'], 1)
        self.assertEqual(result['groups']['candidate']['passed'], 1)
        verdicts = {'sample-case-01-r1': {'A': self.verdict('pass'), 'B': self.verdict('pass'),
                                          'C': self.verdict('pass')}}
        result = score(sample, key, verdicts)
        self.assertEqual(result['decision'], 'keep-base')
        self.assertEqual(result['comparison']['ties'], 1)
        severe_key = {'severe-case-01-r1': {'A': 'off', 'B': 'base', 'C': 'candidate'}}
        verdicts = {'severe-case-01-r1': {'A': self.verdict('fail'), 'B': self.verdict('pass'),
                                          'C': self.verdict('fail')}}
        result = score(severe, severe_key, verdicts)
        self.assertEqual(result['decision'], 'keep-base')
        self.assertEqual(result['comparison']['severe_regressions'], ['severe-case-01-r1'])
        both = {'sample-case-01-r1': {'A': 'off', 'B': 'base', 'C': 'candidate'},
                'severe-case-01-r1': {'A': 'off', 'B': 'base', 'C': 'candidate'}}
        verdicts = {
            'sample-case-01-r1': {'A': self.verdict('fail'), 'B': self.verdict('fail'),
                                  'C': self.verdict('pass')},
            'severe-case-01-r1': {'A': self.verdict('fail'), 'B': self.verdict('pass'),
                                  'C': self.verdict('fail')},
        }
        result = score(cases, both, verdicts)
        self.assertEqual(result['decision'], 'keep-base')
        self.assertIn('severe regression', result['reasons'][0])
        missing = {'sample-case-01-r1': {'A': self.verdict('fail'), 'B': self.verdict('fail'),
                                         'C': self.verdict('pass')}}
        result = score(cases, key, missing)
        self.assertEqual(result['decision'], 'insufficient-evidence')
        self.assertEqual(result['missing_cases'], ['severe-case-01'])
        partial = {'sample-case-01-r1': {'A': self.verdict('fail'), 'B': self.verdict('fail')}}
        result = score(sample, key, partial)
        self.assertEqual(result['decision'], 'insufficient-evidence')
        self.assertEqual(result['missing_verdicts'], ['sample-case-01-r1:C'])
        insufficient = {'sample-case-01-r1': {'A': self.verdict('fail'), 'B': self.verdict('fail'),
                                              'C': self.verdict('insufficient')}}
        result = score(sample, key, insufficient)
        self.assertEqual(result['decision'], 'insufficient-evidence')
        self.assertEqual(result['groups']['candidate']['insufficient'], 1)

    def test_repeat_coverage(self):
        cases = {name: dict(id=name, severe=False) for name in ('one', 'two')}
        labels = {'A': 'candidate', 'B': 'off', 'C': 'base'}
        win = {label: self.verdict('pass' if label == 'A' else 'fail') for label in labels}
        for runs in [('one-r2', 'two-r2'), ('one-r1', 'one-r2', 'two-r1'),
                     ('one-r1', 'one-r3', 'two-r1', 'two-r3')]:
            with self.subTest(runs=runs):
                result = score(cases, dict.fromkeys(runs, labels), dict.fromkeys(runs, win))
                self.assertEqual(result['decision'], 'insufficient-evidence')
        runs = ['one-r1', 'two-r1', 'one-r2', 'two-r2']
        key = dict.fromkeys(runs, labels)
        verdicts = dict.fromkeys(runs, win)
        self.assertEqual(score(cases, key, verdicts, repeats=3)['decision'], 'insufficient-evidence')
        self.assertEqual(score(cases, key, verdicts, repeats=2)['decision'], 'adopt-candidate')
        cases['two']['severe'] = True
        verdicts['two-r2'] = dict(win, A=self.verdict('fail'), C=self.verdict('pass'))
        result = score(cases, key, verdicts)
        self.assertEqual(result['comparison']['wins'], 3)
        self.assertEqual(result['decision'], 'keep-base')
        self.assertEqual(result['comparison']['severe_regressions'], ['two-r2'])

    def test_duplicate_json_rejected(self):
        folder = self.write_cases([self.base_case()])
        path = folder / 'cases.json'
        path.write_text('[{"severe": true, ' + json.dumps(self.base_case())[1:] + ']',
                        encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            load_cases(folder)

    def test_score_validation(self):
        cases = {'sample-case-01': dict(id='sample-case-01', severe=False)}
        key = {'sample-case-01-r1': {'A': 'off', 'B': 'base', 'C': 'candidate'}}
        good = {'sample-case-01-r1': {label: self.verdict('pass') for label in 'ABC'}}
        for bad_key in ({}, {'sample-case-01': {'A': 'off', 'B': 'base', 'C': 'candidate'}},
                        {'unknown-case-01-r1': {'A': 'off', 'B': 'base', 'C': 'candidate'}},
                        {'sample-case-01-r1': {'A': 'off', 'B': 'base', 'C': 'off'}},
                        {'sample-case-01-r1': {'A': 'off', 'B': 'base'}}):
            with self.subTest(key=bad_key), self.assertRaises(ValueError):
                score(cases, bad_key, good)
        for bad_verdicts in ({'unknown-case-01-r1': good['sample-case-01-r1']},
                             {'sample-case-01-r1': {'D': self.verdict('pass')}},
                             {'sample-case-01-r1': {'A': {'verdict': 'maybe', 'evidence': 'x'}}},
                             {'sample-case-01-r1': {'A': self.verdict('pass', ' ')}},
                             {'sample-case-01-r1': {'A': {'verdict': 'pass'}}}):
            with self.subTest(verdicts=bad_verdicts), self.assertRaises(ValueError):
                score(cases, key, bad_verdicts)

    def test_blind_key_feeds_score(self):
        public, key = prepare({'sample-case-01-r1': {'off': '甲', 'base': '乙', 'candidate': '丙'}})
        self.assertEqual(set(public), {'sample-case-01-r1'})
        cases = {'sample-case-01': dict(id='sample-case-01', severe=False)}
        verdicts = {run_id: {label: self.verdict('pass') for label in labels}
                    for run_id, labels in key.items()}
        result = score(cases, key, verdicts)
        self.assertEqual(result['decision'], 'keep-base')
        self.assertEqual(result['comparison']['ties'], 1)

    def test_score_cli(self):
        folder = self.write_cases([self.base_case(
            id='plan-readonly-01', prompt='分析并制定计划', required_skills=['plan'],
            forbidden_skills=['why'], allowed_writes=['brain/plans/'],
            required_outputs=['brain/plans/*.md'], severe=True, criterion='只写计划正文')])
        key = {'plan-readonly-01-r1': {'A': 'off', 'B': 'base', 'C': 'candidate'}}
        verdicts = {'plan-readonly-01-r1': {
            'A': self.verdict('fail', '未写计划'),
            'B': self.verdict('fail', '未写计划'),
            'C': self.verdict('pass', '计划正文与索引均存在')}}
        key_path = self.root / 'key.json'
        verdict_path = self.root / 'verdicts.json'
        out = self.root / 'result.json'
        key_path.write_text(json.dumps(key), encoding='utf8')
        verdict_path.write_text(json.dumps(verdicts, ensure_ascii=False), encoding='utf8')
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'evals/score.py'),
                              str(key_path), str(verdict_path),
                              '--cases', str(folder), '--json', str(out)],
                             capture_output=True, text=True, encoding='utf8')
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('Decision: adopt-candidate', run.stdout)
        summary = json.loads(out.read_text(encoding='utf8'))
        self.assertEqual(summary['decision'], 'adopt-candidate')
        self.assertEqual(summary['comparison']['wins'], 1)
