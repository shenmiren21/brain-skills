import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Optimize(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        source = Path(__file__).resolve().parents[1] / 'skills/optimize'
        script = source / 'scripts/compare.py'
        self.assertTrue(source.is_dir(), f'缺少被测实现目录：{source}')
        self.assertTrue(script.is_file(), f'缺少被测实现脚本：{script}')
        self.skill = shutil.copytree(source, self.root / '独立 安装')
        self.records = [dict(project='A', workload='build', environment='cold', unit='ms',
                             checks='suite-v1', run=str(number), phase=phase, value=value, passed=True)
                        for number in range(3) for phase, value in
                        [('before', 100 + number), ('after', 80 + number)]]

    def measure(self, success):
        source = self.root / 'metrics.json'
        source.write_text(json.dumps(self.records), encoding='utf8')
        result = subprocess.run([sys.executable, '-B', self.skill / 'scripts/compare.py',
                                 source, '--project', 'A'], cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        if success:
            return json.loads(result.stdout)
        self.assertFalse(result.stdout)

    def test_comparison(self):
        self.assertEqual(self.measure(True), dict(unit='ms', pairs=3, before=101, after=81,
                                                 median_saving=20, slower_pairs=0, worst_saving=20))
        self.records[1]['value'] = 130
        self.records[3]['value'] = 140
        self.assertLess(self.measure(True)['median_saving'], 0)

    def test_median_hides_regression(self):
        self.records[-1]['value'] = 1102
        result = self.measure(True)
        self.assertEqual(result['median_saving'], 20)
        self.assertEqual(result['after'], 81)
        self.assertEqual(result['slower_pairs'], 1)
        self.assertEqual(result['worst_saving'], -1000)

    def test_incomparable(self):
        original = self.records[-1]
        for field, value in dict(project='B', workload='other', environment='warm', unit='tokens',
                                 checks='weaker', passed=False, phase='before', run='1',
                                 value=float('nan')).items():
            with self.subTest(field=field):
                self.records[-1] = dict(original, **{field: value})
                self.measure(False)
        self.records.pop()
        self.measure(False)
        self.records.pop()
        self.measure(False)
        self.records = self.records[:2]
        self.measure(False)

    def test_publication_limits(self):
        body = (self.skill / 'SKILL.md').read_text(encoding='utf8')
        self.assertIn('只有独立挑战仍成立且实测通过', body)
        self.assertIn('均须事前取得人类对具体动作的明确批准', body)
        self.assertIn('禁止直推 main', body)
