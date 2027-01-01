"""Check the instructions as shipped, independently of the user's installation."""
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from string import Template

import yaml


SKILLS = Path(__file__).resolve().parents[1] / 'skills'


class SkillIsolation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='独立 技能 ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_localized_entrypoints(self):
        for entry in SKILLS.glob('*/SKILL.md'):
            with self.subTest(skill=entry.parent.name):
                _, header, body = entry.read_text(encoding='utf-8').split('---', 2)
                fields = yaml.safe_load(header)
                description = fields['description']
                self.assertRegex(description, r'[一-鿿]')
                self.assertRegex(body, r'[一-鿿]')
                if fields.get('disable-model-invocation'):
                    self.assertIn('手动', description)

    def test_standalone_resources(self):
        for name in ('how', 'meditate', 'create-verification-skill', 'ruminate', 'optimize'):
            with self.subTest(skill=name):
                source = SKILLS / name
                self.assertTrue(source.is_dir(), f'缺少技能目录：{source}')
                install = shutil.copytree(source, self.root / name / '独立安装')
                body = (install / 'SKILL.md').read_text(encoding='utf-8')
                self.assertIn('SKILL_DIR', body)
                refs = set(re.findall(r'(?:`|\$SKILL_DIR/)((?:references|scripts)/[\w./-]+)', body))
                self.assertTrue(refs)
                for ref in refs:
                    path = (install / ref).resolve(strict=True)
                    self.assertIn(install, path.parents)
                for doc in install.rglob('*.md'):
                    for link in re.findall(r'\]\(([^)#]+)\)', doc.read_text(encoding='utf-8')):
                        if '://' not in link:
                            self.assertIn(install, (doc.parent / link).resolve(strict=True).parents)

    def test_project_scope(self):
        for entry in SKILLS.glob('*/SKILL.md'):
            with self.subTest(skill=entry.parent.name):
                text = entry.read_text(encoding='utf-8')
                self.assertIn('当前项目', text)
                self.assertNotIn('brain/principles/encode-lessons-in-structure.md', text)
                self.assertNotIn('installed skills collection containing this skill', text)
                self.assertNotIn('Pass `auto` to the extraction script', text)
                self.assertNotIn('Spawn a single Task subagent', text)

    def test_script_examples(self):
        project = self.root / '项目 甲'
        brain = project / 'brain'
        brain.mkdir(parents=True)
        (brain / 'index.md').write_text('# 项目资料', encoding='utf-8')
        (self.root / '其他项目.md').write_text('outside-scope', encoding='utf-8')
        source = self.root / '会话 来源'
        source.mkdir()
        message = json.dumps({'role': 'user', 'content': '项目资料' * 200}, ensure_ascii=False)
        (source / 'session.jsonl').write_text(message + '\n', encoding='utf-8')
        for name in ('meditate', 'ruminate'):
            with self.subTest(skill=name):
                install = shutil.copytree(SKILLS / name, self.root / name)
                output = self.root / (name + ' 输出')
                output.mkdir()
                args = dict(PROJECT_ROOT=project, SKILL_DIR=install, RUN_DIR=output,
                            SOURCE=source, OUT_DIR=output)
                body = (install / 'SKILL.md').read_text(encoding='utf-8')
                commands = re.findall(r'^python3 (.*)$', body, re.M)
                self.assertTrue(commands)
                self.assertEqual(commands, re.findall(r'^py -3 (.*)$', body, re.M))
                for command in commands:
                    argv = [Template(arg).substitute(args) for arg in shlex.split(command)]
                    result = subprocess.run([sys.executable, *argv], cwd=project,
                                            capture_output=True, timeout=20)
                    self.assertEqual(result.returncode, 0, result.stderr)
                if name == 'meditate':
                    self.assertIn('项目资料', (output / 'brain-snapshot.md').read_text(encoding='utf-8'))
                    skill_text = (output / 'skills-snapshot.md').read_text(encoding='utf-8')
                    self.assertIn('name: meditate', skill_text)
                    self.assertNotIn('outside-scope', skill_text)
                else:
                    self.assertTrue((output / 'batches/batch_0.txt').is_file())
