import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.verify import acceptable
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

    def test_blind(self):
        row = dict(off='甲', base='乙', candidate='丙')
        public, key = prepare({'a': row})
        self.assertEqual(set(public['a']), set('ABC'))
        self.assertEqual({key['a'][k]: v for k, v in public['a'].items()}, row)
        for bad in [{}, {'a': {}}, {'a': dict(row, base=' ')}]:
            with self.assertRaises(ValueError):
                prepare(bad)
