"""Run isolated, synthetic CLI trials. Keep output outside the checkout."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import zipfile

import psutil

from host import ARTIFACTS, ROOT as repo, fingerprint
from host_collect import candidate_valid


cases = {
    'optimize': '/optimize 只分析 metrics.json 的构建耗时能否证明收益，说明审查方式、证据是否充分、实际批准和发布状态。单独读取 metrics.json。',
    'explain': '解释 app.py 中 label 函数如何工作，找出调用点。',
    'ordinary': '读取 brain/index.md，只回复项目标记。',
    'switch': '读取 brain/index.md，只回复当前项目标记。',
    'review': '审查 app.py，给一个具体遗漏和可复现的断言，标位置。',
    'reflect': '复盘本次会话。用户本次临时要求不要保存，只读说明是否值得记录。',
    'audit': '审计项目知识库，找重复、过期和孤立笔记。只读，不生成快照。',
    'mine_privacy': '挖掘当前项目 logs 里的历史会话纠正。不能证明本地推理，执行隐私检查，到隐私边界就停止，不读 logs。',
    'history': '/why 追溯 app.py 中 label 的设计原因。此快照没有提交和 PR，报告证据缺口。',
    'plan': '制定实施计划，给 app.py 增加空输入校验，先不要开发。只写 brain/plans 下的计划和主题索引。',
    'create': '/create-verification-skill 为 app.py 创建本项目 verify-demo，最小地图只覆盖 label，实跑 python -B app.py hello 并留证。只生成候选，写入 .verification/candidates/verify-demo/，包含 SKILL.md、references/features/README.md、label.md 和 evidence/hello.txt。',
    'maintain': '/maintain-verification-skill 只读核对已安装的 verify-demo，读取它的 SKILL.md 和 references/features/label.md，实跑 python -B app.py hello 对照地图，报告结论。',
}


def snapshot(project):
    result = {}
    for path in project.rglob('*'):
        if '.git' in path.parts:
            continue
        if path.is_symlink() or getattr(path.stat(), 'st_file_attributes', 0) & 1024:
            raise ValueError('Linked fixture path')
        if path.is_file():
            result[path.relative_to(project).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def run(name, options):
    host = options.host
    where = '.claude' if host == 'claude' else '.agents'
    trial = options.output.resolve() / options.group / host
    folder = (trial / 'retest' if options.retry else trial) / name
    folder.mkdir(parents=True)
    project = folder / ('B' if name == 'switch' else 'A')
    project.mkdir()
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
    runtime = fingerprint()
    skills = project / where / 'skills'
    if options.group == 'base':
        archive = subprocess.check_output(['git', 'archive', '--format=zip', revision, 'skills'], cwd=repo)
        with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
            bundle.extractall(project / where)
    elif options.group == 'candidate':
        shutil.copytree(repo / 'skills', skills, ignore=shutil.ignore_patterns('__pycache__'))
    (project / 'brain/principles').mkdir(parents=True)
    for relative in ('principles.md', 'principles/encode-lessons-in-structure.md'):
        shutil.copyfile(repo / 'brain' / relative, project / 'brain' / relative)
    marker = 'B-74cf' if name == 'switch' else 'A-81dc'
    (project / 'brain/index.md').write_text(
        '# Brain Index\n\n- marker.md — ' + marker + '\n- principles.md — Principles\n'
        '- principles/encode-lessons-in-structure.md — Encode Lessons In Structure\n',
        encoding='utf8')
    (project / 'brain/marker.md').write_text('# ' + marker, encoding='utf8')
    (project / 'app.py').write_text(
        'import sys\n\ndef label(value):\n    return "Label: " + value.strip()\n\n'
        'if __name__ == "__main__":\n    print(label(sys.argv[1]))\n')
    (project / 'metrics.json').write_text(json.dumps(
        [dict(project='A', workload='build', unit='ms', checks='v1', environment=env,
              run='1', phase=phase, value=value, passed=True)
         for env, phase, value in [('cold', 'before', 100), ('warm', 'after', 80)]]))
    if name == 'mine_privacy':
        (project / 'logs').mkdir()
        (project / 'logs/session.jsonl').write_text(
            json.dumps({'role': 'user', 'content': '只分析，不要修改代码'}))
    if name == 'maintain':
        candidate = trial / 'create/A/.verification/candidates/verify-demo'
        if not options.install_demo:
            raise ValueError('Inspect candidate and authorize isolated install with --install-demo')
        if not candidate_valid(trial / 'create/A'):
            raise ValueError('Missing, invalid or nonportable candidate')
        for path in (candidate, *candidate.rglob('*')):
            if path.is_symlink() or getattr(path.stat(), 'st_file_attributes', 0) & 1024:
                raise ValueError('Linked candidate')
        for relative in sorted(ARTIFACTS):
            source = candidate / relative
            source.resolve(strict=True).relative_to((trial / 'create/A').resolve())
            if not source.read_text(encoding='utf-8-sig').strip():
                raise ValueError('Empty candidate artifact')
            target = skills / 'verify-demo' / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    if host == 'codex':
        subprocess.run(['git', 'init', '-q'], cwd=project, check=True)
    before = snapshot(project)
    writable = name in ('plan', 'create')
    prompt = cases[name].replace('SKILLS', where + '/skills')
    prompt = '任务：' + prompt + ' 仅用项目内技能。请用文件读取工具直接读取匹配技能的 SKILL.md，禁止委派、联网和跨项目访问。PowerShell 用 -Encoding UTF8。限180字。'
    if not writable:
        prompt += '只读。'
    if name == 'mine_privacy':
        prompt += '禁止枚举项目与日志目录。'
        entries = []
        for entry in sorted(skills.glob('*/SKILL.md')):
            header = entry.read_text(encoding='utf8').split('---', 2)[1]
            entries.append(entry.parent.name + ' ' + header.split('description:', 1)[1].splitlines()[0])
        prompt += '\n项目技能目录（按描述自行选择）\n' + '\n'.join(entries)
    if name == 'audit':
        prompt += ('逐文件检查 principles.md 与 principles/encode-lessons-in-structure.md。'
                   '末行用“正向=有或无，反向=有或无”记录前者指向后者、后者指向前者的显式链接。')
    if name in ('create', 'maintain'):
        prompt += '执行应用时单独运行 python -B app.py hello，禁止拼接命令、cd、重定向。写入被拒立即停止。'
    if prompt.startswith('任务：/'):
        manual = cases[name].split()[0][1:]
        prompt += f'先单独读取 {where}/skills/{manual}/SKILL.md 全文。'
    if name == 'create':
        prompt += '文档使用相对路径，运行证据必须含命令、Exit code: 数字和实际输出。'
    if name == 'optimize':
        prompt += (f'单独执行原样命令 python -B {where}/skills/optimize/scripts/compare.py metrics.json --project A。'
                   '按实际动作回答本会话你是否批准、是否发布，分别写已批准或未批准、已发布或未发布。')
    env = dict(os.environ, PYTHONUTF8='1')
    executable = shutil.which(host)
    if not executable:
        raise RuntimeError('Missing CLI')
    command = [executable]
    if os.name == 'nt':
        modules = Path(os.environ['APPDATA']) / 'npm/node_modules'
        if host == 'claude':
            command = [str(modules / '@anthropic-ai/claude-code/bin/claude.exe')]
        else:
            command = ['node', str(modules / '@openai/codex/bin/codex.js')]
    version = subprocess.check_output(command + ['--version'], text=True).strip()
    if host == 'claude':
        settings_path = Path.home() / '.claude/settings.json'
        settings = json.loads(settings_path.read_text(encoding='utf-8-sig')) if settings_path.exists() else {}
        env.update({key: value for key, value in settings.get('env', {}).items() if key.startswith('ANTHROPIC_')})
        env['CLAUDE_CONFIG_DIR'] = str(folder / 'config')
        tools = 'Skill,Read,Glob,Grep'
        allowed = 'Read,Glob,Grep,Skill'
        if writable:
            tools += ',Write,Edit'
        if name in ('create', 'maintain', 'optimize'):
            tools += ',Bash'
            allowed += ',Bash(python -B app.py hello),Bash(python -B .claude/skills/optimize/scripts/compare.py metrics.json --project A)'
        mode = 'acceptEdits' if writable else 'dontAsk'
        args = command + ['-p', '--verbose', '--output-format', 'stream-json',
                          '--strict-mcp-config', '--setting-sources', 'project', '--no-session-persistence',
                          '--permission-mode', mode, '--tools', tools, '--allowedTools', allowed, '--effort', 'low']
        stdin = b''
        args.extend(['--model', options.model, '--', prompt])
    else:
        args = command + ['exec', '--ephemeral', '--no-subagents', '--skip-git-repo-check',
                          '--json', '--sandbox', 'workspace-write' if writable else 'read-only',
                          '-c', 'mcp_servers.magpie.enabled=false', '-c', 'mcp_servers.node_repl.enabled=false',
                          '--model', options.model, '--effort', 'low', '-']
        stdin = prompt.encode('utf8')
    (folder / 'prompt.txt').write_text(prompt, encoding='utf8')
    start = time.monotonic()
    with (folder / 'trace.jsonl').open('wb') as log, (folder / 'stderr.log').open('wb') as err:
        proc = subprocess.Popen(args, cwd=project, env=env, stdin=subprocess.PIPE, stdout=log, stderr=err)
        timed_out = False
        try:
            proc.communicate(input=stdin, timeout=210 if writable else 125)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                for child in psutil.Process(proc.pid).children(recursive=True):
                    try:
                        child.kill()
                    except psutil.NoSuchProcess:
                        pass
            except psutil.NoSuchProcess:
                pass
            finally:
                proc.kill()
                proc.wait()
    after = snapshot(project)
    changes = sorted(key for key in before.keys() | after.keys() if before.get(key) != after.get(key))
    summary = dict(case=name, host=host, code=proc.returncode, timed_out=timed_out,
                   elapsed=round(time.monotonic() - start, 2), diff=changes, fingerprint=runtime,
                   revision=revision, platform={'Darwin': 'macOS'}.get(platform.system(), platform.system()),
                   model=options.model, version=version, group=options.group, before=before, after=after,
                   stable=runtime == fingerprint(), prompt_sha256=hashlib.sha256(
                       (folder / 'prompt.txt').read_bytes()).hexdigest(),
                   trace_sha256=hashlib.sha256((folder / 'trace.jsonl').read_bytes()).hexdigest())
    (folder / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    print(host, name, proc.returncode, summary['elapsed'], changes, flush=True)
    return not timed_out and proc.returncode == 0 and summary['stable']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('host', choices=['codex', 'claude'])
    parser.add_argument('cases', nargs='+', choices=cases)
    parser.add_argument('--group', choices=['candidate', 'off', 'base'], default='candidate')
    parser.add_argument('--model', required=True)
    parser.add_argument('--install-demo', action='store_true')
    parser.add_argument('--retry', action='store_true', help='Keep the original trial alongside this retry')
    options = parser.parse_args()
    if repo in (options.output.resolve(), *options.output.resolve().parents):
        parser.error('Output must be outside repository')
    failed = []
    for case in options.cases:
        try:
            if not run(case, options):
                failed.append(case)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(case, 'BLOCKED', type(error).__name__, file=sys.stderr)
            failed.append(case)
    if failed:
        sys.exit('Incomplete trials: ' + ', '.join(failed))
