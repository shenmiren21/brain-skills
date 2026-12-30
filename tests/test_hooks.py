"""Exercise both hook commands using synthetic Antigravity stdin, never real user config."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'scripts/brain_index.py'


class Hooks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.project = base / '项目 A'
        self.config = base / '配置 B'
        self.brain = self.project / 'brain'
        self.brain.mkdir(parents=True)
        (self.config / 'brain').mkdir(parents=True)
        self.other = self.config / 'brain/index.md'
        self.other.write_bytes(b'other')
        self.note = self.brain / '子 标题.MD'
        self.note.write_text('# 中文😀', encoding='utf-8-sig')
        self.index = self.brain / 'index.md'
        self.event = dict(workspacePaths=[str(self.project)], cwd=str(self.project),
                          hookEventName='PostToolUse',
                          toolCall=dict(name='write_file', args=dict(Path=str(self.note))))

    def run_cli(self, *argv, ok=True):
        result = subprocess.run([sys.executable, '-B', CLI, *argv], cwd=self.config,
                                input=json.dumps(self.event, ensure_ascii=False).encode(),
                                env=dict(os.environ, PYTHONUTF8='0', PYTHONIOENCODING='ascii'),
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        self.assertEqual(self.other.read_bytes(), b'other')
        return result.stdout.decode('utf-8')

    def hook(self, action):
        return json.loads(self.run_cli(action, '--antigravity'))

    def test_events(self):
        self.assertEqual(self.hook('rebuild'), {})
        text = self.index.read_text(encoding='utf-8')
        self.assertIn('子 标题.MD — 中文😀', text)
        self.event = dict(hookEventName='SessionStart', workspacePaths=[str(self.project)])
        self.assertEqual(self.hook('inject'), {'injectSteps': [{'systemMessage': {'systemMessage': text}}]})
        self.index.unlink()
        self.assertEqual(self.hook('inject'), {})

    def test_documented_commands(self):
        import shutil
        doc = (ROOT / 'hooks/README.md').read_text(encoding='utf-8')
        config = json.loads(doc.split('```json\n', 1)[1].split('```', 1)[0])
        start = config['inject-brain']['SessionStart'][0]
        change = config['auto-index-brain']['PostToolUse'][0]
        self.assertEqual(change['matcher'], 'write_file|edit_file')
        target = self.config / '技能 库/scripts/brain_index.py'
        target.parent.mkdir(parents=True)
        shutil.copyfile(CLI, target)
        self.event['toolCall']['name'] = 'edit_file'
        for handler, event in [(change['hooks'][0], 'PostToolUse'), (start, 'SessionStart')]:
            self.event['hookEventName'] = event
            action = 'inject' if event == 'SessionStart' else 'rebuild'
            self.assertEqual(handler['command'],
                             f'py -3 "D:/brain skills/scripts/brain_index.py" {action} --antigravity')
            command = handler['command'].replace('D:/brain skills', target.parents[1].as_posix())
            if os.name != 'nt' or not shutil.which('py'):
                command = command.replace('py -3', f'"{sys.executable}"')
            # Allow Windows launcher initialization without retrying a failed hook.
            timeout = 45 if command.startswith('py -3') else 10
            run = subprocess.run(command, shell=True, cwd=self.config, capture_output=True,
                                 input=json.dumps(self.event).encode(), timeout=timeout)
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads(run.stdout)
            if event == 'PostToolUse':
                self.assertEqual(result, {})
            else:
                self.assertIn('中文😀', result['injectSteps'][0]['systemMessage']['systemMessage'])

    def test_unrelated_events(self):
        for updates in [dict(error='failed'), dict(hookEventName='PreToolUse'),
                        dict(workspacePaths=[]), dict(cwd=str(self.config)),
                        dict(toolCall=dict(name='read_file', args=dict(Path=str(self.note))))]:
            initial = self.event
            self.event = dict(initial, **updates)
            self.assertEqual(self.hook('rebuild'), {})
            self.event = initial
        for path in [self.index, self.other, self.brain / 'a.txt', self.brain / '../a.md']:
            self.event['toolCall']['args']['Path'] = str(path)
            self.assertEqual(self.hook('rebuild'), {})
        self.assertFalse(self.index.exists())

    def test_invalid_cwd_never_selects_single_workspace(self):
        for invalid in (False, 0, [], {}, None, '', 'relative', str(self.note)):
            with self.subTest(cwd=invalid, action='inject'):
                self.index.write_bytes(b'current')
                self.event.update(hookEventName='SessionStart', cwd=invalid)
                self.assertEqual(self.hook('inject'), {})
            with self.subTest(cwd=invalid, action='rebuild'):
                self.index.unlink()
                self.event.update(hookEventName='PostToolUse', cwd=invalid)
                self.assertEqual(self.hook('rebuild'), {})
                self.assertFalse(self.index.exists())

    def test_workspace_selection(self):
        self.index.write_bytes(b'current')
        nested = self.project / 'nested'
        nested.mkdir()
        self.event = dict(hookEventName='SessionStart',
                          workspacePaths=[str(self.config), str(self.project)])
        self.assertEqual(self.hook('inject'), {})
        self.event['cwd'] = str(nested)
        self.assertIn('current', str(self.hook('inject')))
        (nested / '.git').mkdir()
        self.assertEqual(self.hook('inject'), {})

    def test_linked_directories(self):
        linked = self.brain / 'foreign'
        if os.name == 'nt':
            subprocess.run(['cmd', '/c', 'mklink', '/J', linked, self.other.parent],
                           check=True, capture_output=True)
        else:
            linked.symlink_to(self.other.parent, target_is_directory=True)
        self.run_cli('rebuild', self.brain)
        self.assertNotIn('foreign', self.index.read_text(encoding='utf-8'))
        self.run_cli('inject', linked, ok=False)

    def test_invalid_utf8_after_heading(self):
        self.index.write_bytes(b'# Brain Index\n\n- prior.md\n')
        (self.brain / 'broken.md').write_bytes(b'# title\n' + b'x' * 65536 + b'\xff')
        self.run_cli('rebuild', self.brain, ok=False)
        self.assertEqual(self.index.read_bytes(), b'# Brain Index\n\n- prior.md\n')

    def test_concurrent_rebuild(self):
        import runpy
        from unittest.mock import patch
        rebuild = runpy.run_path(str(CLI))['rebuild']
        replace = os.replace
        children = []

        def late_replace(src, dst):
            (self.brain / 'later.md').write_bytes(b'# Later')
            child = subprocess.Popen([sys.executable, '-B', CLI, 'rebuild', self.brain])
            children.append(child)
            try:
                child.wait(timeout=0.6)
            except subprocess.TimeoutExpired:
                pass  # Serialized writer waits until the first publish completes.
            replace(src, dst)

        with patch('os.replace', late_replace):
            rebuild(self.brain)
        self.assertEqual(children[0].wait(timeout=12), 0)
        self.assertIn('later.md', self.index.read_text(encoding='utf8'))

    def test_priority_and_manual_index(self):
        self.index.write_bytes(b'personal annotations')
        self.run_cli('rebuild', self.brain, ok=False)
        self.assertEqual(self.index.read_bytes(), b'personal annotations')
        self.index.unlink()
        (self.brain / 'principles.md').write_bytes(b'# Principles' + b'x'*300)
        for i in range(12):
            folder = self.brain / str(i)
            folder.mkdir()
            (folder / 'index.md').write_bytes(b'# Topic')
        self.run_cli('rebuild', self.brain)
        text = self.run_cli('inject', self.brain, '--max-chars', '128')
        self.assertIn('principles.md', text)
        self.assertLessEqual(len(text), 128)
