"""Offline regression tests. All user data and upstream repos are synthetic."""
import json
import re
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
EXTRACT = SKILLS / "ruminate/scripts/extract-conversations.py"
SNAP = SKILLS / "meditate/scripts/snapshot.py"
shell = unittest.skipUnless(shutil.which("sh"), "requires sh")


class Runtime(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.project = self.home / "项目 A"
        self.project.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        PYTHONUTF8="1")
        self.logs = self.home / ".gemini/antigravity/brain/session/.system_generated/logs"
        self.logs.mkdir(parents=True)
        self.out = self.home / "output"
        self.brain = self.project / "brain"

    def command(self, *args, ok=True):
        if args[0] == "sh":
            args = [arg.as_posix() if isinstance(arg, Path) else arg for arg in args]
        result = subprocess.run(args, cwd=self.project, env=self.env, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout.decode("utf-8")

    def record(self, name, year=2026, size=600):
        path = self.logs / name
        path.write_text(json.dumps(dict(source="USER_EXPLICIT", content="x" * size)),
                        encoding="utf-8")
        stamp = datetime(year, 5, 1, 12).timestamp()
        os.utime(path, (stamp, stamp))

    def test_inventory(self):
        skills = list(SKILLS.glob("*/SKILL.md"))
        self.assertEqual(len(skills), 11)
        readme = (ROOT / 'README.md').read_text(encoding='utf8')
        self.assertIn(f'{len(skills)} 个独立技能', readme)
        self.assertIn(f'{len(list((ROOT / "hooks").glob("*.sh")))} 个可选', readme)
        self.assertEqual(len(list((ROOT / "hooks").glob("*.sh"))), 2)
        for path in skills:
            meta = path.read_text(encoding="utf-8").split("---")[1]
            self.assertIn("name: " + path.parent.name + "\n", meta)
            self.assertIn("description:", meta)

    def test_hidden_transcript_once(self):
        self.record("transcript.jsonl")
        self.command(sys.executable, EXTRACT, "auto", self.out)
        self.assertEqual(len(list(self.out.glob("*.txt"))), 1)
        self.assertEqual(len(list((self.out / "batches").glob("*.txt"))), 1)

    def test_date_and_size(self):
        self.record("valid.jsonl")
        self.record("old.jsonl", year=2024)
        self.record("future.jsonl", year=2027)
        self.record("small.jsonl", size=25)
        self.command(sys.executable, EXTRACT, self.logs, self.out,
                     "--min-size", "500", "--from", "2026-05-01", "--to", "2026-05-01")
        self.assertEqual(list(self.out.glob("*.txt")), [self.out / "000_valid.txt"])

    def test_no_stale_batches(self):
        self.out.mkdir()
        marker = self.out / "previous.txt"
        marker.write_bytes(b"keep")
        self.command(sys.executable, EXTRACT, self.logs, self.out, ok=False)
        self.assertEqual(marker.read_bytes(), b"keep")

    def test_snapshot_from_global_install(self):
        self.brain.mkdir()
        (self.brain / "中文.md").write_text("# 计划", encoding="utf-8")
        self.command(sys.executable, SNAP, self.brain, self.out)
        self.assertIn("brain/中文.md ===\n# 计划", self.out.read_text(encoding="utf-8"))

    def test_snapshot_failure_keeps_prior(self):
        self.out.write_bytes(b"prior")
        for case in ("missing", "empty", "broken"):
            if case == "empty":
                self.brain.mkdir()
            if case == "broken":
                (self.brain / "bad.md").write_bytes(bytes([255]))
            self.command(sys.executable, SNAP, self.brain, self.out, ok=False)
            self.assertEqual(self.out.read_bytes(), b"prior")

    @shell
    def test_wrapper(self):
        self.brain.mkdir()
        (self.brain / "note.md").write_bytes(b"# Note")
        self.command("sh", SNAP.with_suffix(".sh"), self.brain, self.out)
        self.assertIn(b"# Note", self.out.read_bytes())

    @shell
    def test_hooks(self):
        inject = ROOT / "hooks/inject-brain.sh"
        self.assertEqual(self.command("sh", inject), "")
        (self.brain / "plans").mkdir(parents=True)
        (self.brain / "plans/index.md").write_bytes(b"# Plans")
        for _ in range(2):
            self.command("sh", ROOT / "hooks/auto-index-brain.sh", self.brain)
            self.assertEqual(self.command("sh", inject), "# Brain Index\n\n- plans/index.md — Plans\n")

    @shell
    def test_sync_offline(self):
        script = self.project / "scripts/fetch-upstream.sh"
        script.parent.mkdir()
        shutil.copy(ROOT / "scripts" / script.name, script)
        cache = self.project / ".upstream-cache"
        for repo in ("brainmaxxing", "how", "cursor-plugins"):
            (cache / repo / ".git").mkdir(parents=True)
        for path in SKILLS.glob("*/SKILL.md"):
            name = path.parent.name
            if name == 'optimize':
                continue
            upstream = "brainmaxxing/.agents/skills"
            if name == "how":
                upstream = "how/skills"
            elif name in ("why", "create-verification-skill", "maintain-verification-skill"):
                upstream = "cursor-plugins/pstack/skills"
            for root in (self.project / "skills", cache / upstream):
                (root / name).mkdir(parents=True)
                shutil.copy(path, root / name)
        report = self.command("sh", script, "--offline")
        self.assertEqual(report.count("与上游一致"), 10)
        why = self.project / "skills/why/SKILL.md"
        why.write_bytes(b"changed")
        self.assertIn("why: 有差异", self.command("sh", script, "--offline"))
        why.unlink()
        self.command("sh", script, "--offline", ok=False)

    def test_skill_contracts(self):
        import yaml
        manual = {"why", "optimize", "create-verification-skill", "maintain-verification-skill"}
        for path in SKILLS.glob("*/SKILL.md"):
            with self.subTest(skill=path.parent.name):
                _, header, body = path.read_text(encoding="utf-8").split("---", 2)
                fields = yaml.safe_load(header)
                self.assertEqual(fields["name"], path.parent.name)
                self.assertRegex(fields["description"], r"[一-龥]")
                self.assertIs(fields.get("disable-model-invocation", False),
                              fields["name"] in manual)
                self.assertNotIn(".agents/skills/meditate/scripts", body)
                for ref in re.findall(r"`(references/[a-z-]+\.md)`", body):
                    self.assertTrue((path.parent / ref).is_file(), ref)

    def test_standalone_install(self):
        self.record("transcript.jsonl")
        for script in (SNAP, EXTRACT):
            with self.subTest(skill=script.parents[1].name):
                target = self.home / "全局 skills" / script.parents[1].name
                shutil.copytree(script.parents[1], target)
                installed = target / "scripts" / script.name
                if script == SNAP:
                    self.command(sys.executable, installed, target, self.home / "snapshot")
                else:
                    self.command(sys.executable, installed, self.logs, self.out)
                    self.assertEqual(len(list(self.out.glob("*.txt"))), 1)
                shutil.rmtree(target)

    def test_scoped_history(self):
        self.record("foreign.jsonl")
        local = self.project / "logs"
        local.mkdir()
        (local / "mine.jsonl").write_text(
            'null\n{}\n' + json.dumps(dict(role="user", content="本项目测试"*150)),
            encoding="utf-8")
        self.command(sys.executable, EXTRACT, local, self.out)
        self.assertEqual(list(self.out.glob("*.txt")), [self.out / "000_mine.txt"])

    def test_index_budget_and_isolation(self):
        cli = ROOT / "scripts/brain_index.py"
        other = self.home / "project B/brain"
        other.mkdir(parents=True)
        (other / "index.md").write_bytes(b"other-project")
        plans = self.brain / "plans"
        plans.mkdir(parents=True)
        (plans / "index.md").write_bytes(b"# Plans")
        for n in range(150):
            (plans / f"{n}.md").write_text("# 中文标题", encoding="utf-8")
        self.command(sys.executable, cli, "rebuild", self.brain)
        full = self.command(sys.executable, cli, "inject", self.brain, "--max-chars", "0")
        short = self.command(sys.executable, cli, "inject", self.brain)
        self.assertGreater(len(full), 2400)
        self.assertLessEqual(len(short), 2400)
        self.assertIn("plans/index.md", short)
        self.assertNotIn("other-project", full)
        self.assertEqual(self.command(sys.executable, cli, "inject", other), "other-project")
        self.assertEqual((self.brain / "index.md").read_bytes(), full.encode())
        print(f"Startup characters: {len(full)} -> {len(short)}")

    def test_failed_rebuild_keeps_index(self):
        self.brain.mkdir()
        index = self.brain / "index.md"
        index.write_bytes(b"# Brain Index\n\n- prior.md\n")
        (self.brain / "bad.md").write_bytes(bytes([255]))
        self.command(sys.executable, ROOT / "scripts/brain_index.py", "rebuild",
                     self.brain, ok=False)
        self.assertEqual(index.read_bytes(), b"# Brain Index\n\n- prior.md\n")

    def test_mutations_are_detected(self):
        # Re-run the real regression assertions against isolated faulty copies.
        cases = [
            (EXTRACT, "    publish(files, output, args, counts)", "    publish(files * 2, output, args, counts)",
             "test_hidden_transcript_once", "2 != 1"),
            (EXTRACT, "if args.from_date and modified < args.from_date:", "if False:",
             "test_date_and_size", "old.txt"),
            (SNAP, "source = source.resolve(strict=True)", "output.write_bytes(b'')",
             "test_snapshot_failure_keeps_prior", "prior"),
        ]
        suite = self.home / "tests/test_runtime.py"
        suite.parent.mkdir()
        shutil.copy(__file__, suite)
        for script, original, fault, test, evidence in cases:
            with self.subTest(test=test):
                clone = self.home / script.relative_to(ROOT)
                clone.parent.mkdir(exist_ok=True, parents=True)
                content = script.read_text(encoding="utf-8")
                self.assertEqual(content.count(original), 1)
                cmd = [sys.executable, "-B", "-m", "unittest", "test_runtime.Runtime." + test]
                for faulty in (True, False):
                    clone.write_text(content.replace(original, fault) if faulty else content,
                                     encoding="utf-8")
                    run = subprocess.run(cmd, cwd=suite.parent, env=self.env, capture_output=True)
                    report = run.stderr.decode("utf-8")
                    if faulty:
                        self.assertEqual(run.returncode, 1, report)
                        self.assertIn("AssertionError", report)
                        self.assertIn(evidence, report)
                    else:
                        self.assertEqual(run.returncode, 0, report)
