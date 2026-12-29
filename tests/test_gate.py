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
