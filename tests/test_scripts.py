"""Offline script regressions with isolated homes and no sibling skills."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"


class Scripts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.project = self.home / "项目 A"
        self.project.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        PYTHONUTF8="0", PYTHONIOENCODING="ascii")
        self.install = self.home / "独立 安装"
        self.install.mkdir()
        self.snap = self.install / "snapshot.py"
        self.extract = self.install / "extract-conversations.py"
        shutil.copy(SKILLS / "meditate/scripts/snapshot.py", self.snap)
        shutil.copy(SKILLS / "ruminate/scripts/extract-conversations.py", self.extract)

    def cli(self, script, *args, success=True):
        result = subprocess.run([sys.executable, script, *args], cwd=self.project,
                                env=self.env, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, success, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout.strip()

    def test_no_implicit_auto(self):
        logs = self.home / ".codex/sessions"
        logs.mkdir(parents=True)
        (logs / "other.jsonl").write_text('{"role":"user","content":"' + 'x'*600 + '"}',
                                        encoding="utf-8")
        self.cli(self.extract, "out", success=False)
        self.assertFalse((self.project / "out").exists())

    def test_manifest_portable_across_working_directories(self):
        logs = self.project / "会话 记录"
        logs.mkdir()
        text = '用户：请在这个项目中保留所有中文内容。'
        (logs / "中文.TXT").write_text(text, encoding="utf-8-sig")
        out = self.project / "导出 目录"
        self.assertEqual(self.cli(self.extract, logs.name, out.name, "--min-size", "0"), str(out))
        entry = (out / "batches/batch_0.txt").read_text(encoding="utf-8").strip()
        self.assertTrue(Path(entry).is_absolute())
        self.assertEqual(Path(entry).read_text(encoding="utf-8"), "[USER]: " + text[3:])

    def test_linked_project_excluded(self):
        foreign = self.home / "other"
        foreign.mkdir()
        link = self.project / "linked"
        if os.name == "nt":
            subprocess.run(["cmd", "/d", "/c", "mklink", "/J", link, foreign],
                           check=True, capture_output=True)
            self.addCleanup(link.rmdir)
        else:
            link.symlink_to(foreign, target_is_directory=True)
        (foreign / "private.md").write_bytes(b"foreign")
        (foreign / "private.jsonl").write_bytes(b'{"role":"user","content":"foreign project data"}')
        nested = self.project / 'nested'
        shutil.copytree(foreign, nested)
        (nested / '.git').mkdir()
        (self.project / "知识.MD").write_text("中文知识", encoding="utf-8-sig")
        snap = self.home / "快照 文件.md"
        self.assertEqual(self.cli(self.snap, ".", snap), str(snap))
        self.assertEqual(snap.read_text(encoding="utf-8"), "=== 项目 A/知识.MD ===\n中文知识\n\n")
        out = self.home / "输出"
        self.cli(self.extract, ".", out, "--min-size", "0")
        self.assertEqual(list(out.rglob("*.txt")), [])
        # The project brain/logs directory itself can also be a junction.
        self.cli(self.snap, link, snap, success=False)
        self.cli(self.extract, link, out / 'new', '--min-size', '0', success=False)
        self.assertNotIn('foreign', snap.read_text(encoding='utf-8'))
        self.assertFalse((out / 'new').exists())

    def test_compressed_failure_is_reported(self):
        (self.project / "invalid.jsonl.zstd").write_bytes(b"invalid")
        self.cli(self.extract, ".", "out", "--min-size", "0", success=False)
        self.assertFalse((self.project / "out/batches").exists())

    def test_malformed_codex_record_does_not_hide_following_message(self):
        (self.project / "records.jsonl").write_text(
            '{"payload":{"type":"message","role":"user","content":1}}\n'
            '{"role":"user","content":"保留后续的合法中文对话记录。"}', encoding="utf-8-sig")
        self.cli(self.extract, ".", "~/导出", "--min-size", "0")
        self.assertIn("合法中文", (self.home / "导出/000_records.txt").read_text(encoding="utf-8"))
