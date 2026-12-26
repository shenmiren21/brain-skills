import contextlib
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_skills
import upstream


class Library(unittest.TestCase):
    def test_metadata(self):
        with tempfile.TemporaryDirectory() as dest:
            skill = Path(dest) / "how"
            skill.mkdir()
            path = skill / "SKILL.md"
            path.write_text('---\nname: how\ndescription: "理解代码"\n---\n`references/ref.md`', encoding="utf-8")
            row = "| `how` | help |\n"
            with self.assertRaisesRegex(ValueError, "missing references"):
                check_skills.check(skill, row)
            (skill / "references").mkdir()
            (skill / "references/ref.md").touch()
            check_skills.check(skill, row + "\n## examples\n" + row)
            with self.assertRaisesRegex(ValueError, "duplicated"):
                check_skills.check(skill, row * 2)
            path.write_text(path.read_text(encoding="utf-8").replace("name: how", "name: other"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                check_skills.check(skill, row)

    def test_principle_index(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(upstream.ROOT / "brain/principles", root / "brain/principles")
            index = root / "brain/principles.md"
            shutil.copyfile(upstream.ROOT / "brain/principles.md", index)
            check_skills.check_principles(root)
            original = index.read_text(encoding="utf-8")
            index.write_text(original + "\n- [[principles/prove-it-works]]", encoding="utf-8")
            with self.assertRaises(ValueError):
                check_skills.check_principles(root)
            index.write_text(original, encoding="utf-8")
            (root / "brain/principles/prove-it-works.md").unlink()
            with self.assertRaises(FileNotFoundError):
                check_skills.check_principles(root)

    def test_reference_updates(self):
        def fake_git(folder, command, *args):
            if command == "ls-tree":
                return b"present"
            return args[0].encode() if "/architect/" in args[0] else b"same"

        output = io.StringIO()
        with patch.object(upstream, "git", fake_git), contextlib.redirect_stdout(output):
            upstream.compare_extras(None, "old", "new", "cursor-plugins")
        self.assertIn("plan", output.getvalue())
        self.assertNotIn("reflect", output.getvalue())

    def test_interrogate_only_notifies_review(self):
        def fake_git(folder, command, *args):
            if command == "ls-tree":
                return b"present"
            return args[0].encode() if "/interrogate/" in args[0] else b"same"

        output = io.StringIO()
        with patch.object(upstream, "git", fake_git), contextlib.redirect_stdout(output):
            upstream.compare_extras(None, "old", "new", "cursor-plugins")
        self.assertEqual(output.getvalue().splitlines(),
                         ["参考来源变化，复核 review  pstack/skills/interrogate/SKILL.md"])

    def test_status(self):
        self.assertEqual(upstream.classify(None, b"a", b"a"), "一致")
        self.assertEqual(upstream.classify(None, b"a", None), "本地适配")
        self.assertEqual(upstream.classify(b"a", b"a", None), "上游变更")
        self.assertEqual(upstream.classify(b"a", None, b"b"), "双方改动，需复核")

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_cached_comparison(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(upstream, "ROOT", Path(temp)):
            folder = Path(temp) / ".upstream-cache" / "demo"
            repo = folder / "skills" / "how"
            repo.mkdir(parents=True)
            local = Path(temp) / "skills" / "how"
            local.mkdir(parents=True)

            def git(*args):
                return subprocess.check_output(["git", "-C", str(folder), "-c", "user.name=Fixture",
                    "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", *args])

            git("init", "-q")
            (repo / "SKILL.md").write_bytes(b"old")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD").decode().strip()
            (repo / "SKILL.md").write_bytes(b"upstream")
            (repo / "new.md").write_bytes(b"added")
            git("add", ".")
            git("commit", "-qm", "update")
            git("update-ref", "refs/brain-skills/latest", "HEAD")
            (local / "SKILL.md").write_bytes(b"custom")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                upstream.run("demo", ("test/demo", base, "skills", "how"), True)
            self.assertIn("双方改动，需复核  how/SKILL.md", output.getvalue())
            self.assertIn("上游变更  how/new.md", output.getvalue())
            self.assertEqual((local / "SKILL.md").read_bytes(), b"custom")
