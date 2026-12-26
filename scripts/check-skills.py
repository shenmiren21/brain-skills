#!/usr/bin/env python3
"""最小自检：frontmatter 合法、name 与目录一致、引用文件存在。"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
errors = []
for skill in sorted((root/'skills').iterdir()):
    f = skill/'SKILL.md'
    if not f.exists():
        errors.append(f'{skill.name}: 缺 SKILL.md'); continue
    s = f.read_text()
    m = re.match(r'---\n(.*?)\n---\n', s, re.S)
    if not m:
        errors.append(f'{skill.name}: frontmatter 缺失或格式错'); continue
    fm = m.group(1)
    name = re.search(r'^name:\s*(.+)$', fm, re.M)
    if not name or name.group(1).strip().strip('"\'') != skill.name:
        errors.append(f'{skill.name}: name 与目录不一致')
    if 'description:' not in fm:
        errors.append(f'{skill.name}: 缺 description')
    for ref in re.findall(r'\]\((references/[^)]+|scripts/[^)]+)\)', s):
        if not (skill/ref).exists():
            errors.append(f'{skill.name}: 引用不存在 {ref}')
    if '.agent/skills' in s:
        errors.append(f'{skill.name}: 残留旧路径 .agent/skills')
for e in errors: print('FAIL', e)
print(f'{"FAIL" if errors else "OK"}: {len(list((root/"skills").iterdir()))} skills, {len(errors)} errors')
sys.exit(1 if errors else 0)
