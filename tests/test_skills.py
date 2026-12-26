"""Run with python -m unittest discover -s tests -v. No network or real logs."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SNAP = SKILLS / "meditate/scripts/snapshot.py"
EXTRACT = SKILLS / "ruminate/scripts/extract-conversations.py"
MEASURE = SKILLS / "extract-taste/measure.mjs"


class Smoke(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="skills 中文 [a] ")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.src = self.root / "input"
        self.src.mkdir()
        self.out = self.root / "out"

    def call(self, tool, *args, ok=True):
        result = subprocess.run([sys.executable, "-X", "utf8", tool, self.src, self.out, *args],
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode == 0, ok, result.stderr)

    def test_snapshot_failure_preserves_previous(self):
        self.out.write_bytes(b"prior")
        self.call(SNAP, ok=False)
        (self.src / "invalid.md").write_bytes(b"\xff")
        self.call(SNAP, ok=False)
        shutil.rmtree(self.src)
        self.call(SNAP, ok=False)
        self.assertEqual(self.out.read_bytes(), b"prior")

    def test_snapshot_contents(self):
        for key in ["b", "a"]:
            (self.src / (key + ".md")).write_text("中文", encoding="utf-8")
        self.call(SNAP)
        result = self.out.read_text(encoding="utf-8")
        self.assertLess(result.index("a.md"), result.index("b.md"))
        self.assertEqual(result.count("中文"), 2)

    def log(self, name, role, message):
        item = {"type": role, "message": {"content": message}}
        (self.src / (name + ".jsonl")).write_text(json.dumps(item), encoding="utf-8-sig")

    def test_history_and_reuse(self):
        self.log("small", "user", "不删")
        self.log("long", "user", "字" * 3100 + "保留结尾")
        self.log("answer", "assistant", "x" * 900 + "末尾")
        self.call(EXTRACT, "--batches", "2")
        paths = [Path(p) for f in (self.out / "batches").glob("*.txt")
                 for p in f.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(set(paths)), 3)
        merged = "".join(p.read_text(encoding="utf-8") for p in paths)
        for token in ["不删", "保留结尾", "末尾"]:
            self.assertIn(token, merged)
        self.call(EXTRACT, ok=False)
        self.assertTrue(all(p.exists() for p in paths))

    def test_bad_input(self):
        self.call(EXTRACT, "--batches", "0", ok=False)
        self.call(EXTRACT, ok=False)
        (self.src / "bad.jsonl").write_bytes(b"{bad")
        self.call(EXTRACT, ok=False)
        self.assertFalse((self.out / "batches").exists())

    def test_no_auto_click(self):
        code = MEASURE.read_text(encoding="utf-8")
        self.assertNotRegex(code, r"\.click\s*\(|\bCONSENT\b|mousePressed")

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_measure_syntax(self):
        subprocess.run(["node", "--check", MEASURE], check=True, timeout=15)


if __name__ == "__main__":
    unittest.main()
