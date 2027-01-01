---
name: brain
description: "写入知识库、更新单条笔记、索引与双向链接。全库审计、重复、过期和孤立检查交给 meditate。"
---

# Brain

遇到知识库审计请求，先读取同项目的 meditate 技能并按其审计流程执行。只读审计期间禁止重建索引。

只在当前项目根目录维护 `brain/`，不从技能安装目录、其他项目或全局记忆补齐内容。先检查实际路径，跳过越界链接。 中文请求用中文答复。

长期结论记录 `scope`、`status`、`source`、`last_verified` 和原始证据标识。区分明确指令、已核实事实、推断和废弃规则。一次性要求只用于当前任务。相同会话、重复导出和转述只计一次，冲突或过期时先核实，保留适用条件，待确认内容不得作为强制规则。

Read the active project index, then only the matching topic index and notes. Keep transient task details in plans. Store durable project facts once, with source and date when volatile. Prefer a check for enforceable invariants. Never mix projects. Keep shared skill edits and bulk rewrites on a tested branch. Require explicit approval for global replacement, irreversible deletion or publication.

Persistent memory across sessions. Obsidian vault at `brain/`.

The brain is the foundation of the entire workflow — every agent, skill, and session reads it. Low-quality or speculative content degrades everything downstream. Before adding anything, ask: "Does this genuinely improve how the system operates?" If the answer isn't a clear yes, don't write it.

## Install Model

Skills install globally (or are supplied by a gateway such as
magpie); `brain/` lives per project, at the project root. Never
install brain globally — projects would pollute each other.

For writes, create only the missing parts of the project skeleton: `brain/index.md`,
`brain/principles.md`, `brain/principles/`, `brain/codebase/`,
`brain/plans/`. Preserve existing files. For reads, report missing notes without creating them.

## Before Writing

Read `brain/index.md` first. Then read the relevant entrypoint for your topic:

- `brain/principles.md` for principle updates

For directories without a dedicated index file yet, scan nearby files directly and edit an existing note when possible.

## Structure

```
brain/
├── index.md              <- root entry point, links to everything
├── principles.md         <- index for principles/
├── principles/           <- engineering and design principles
├── codebase/             <- project-specific knowledge and gotchas
└── plans/                <- feature plans
```

**Rules:**

- One topic per file. `brain/codebase/deploy-gotchas.md`, not a mega-file.
- Verify the generated root and maintain `brain/principles.md`.
- If you introduce a new top-level category, add an index-style entrypoint for it (links only, no inlined content).
- `brain/index.md` is the root. Every brain file must be reachable from it.
- File names: lowercase, hyphenated. `worktree-gotchas.md`.

## Wikilinks

Format: `[[section/file-name]]`. Resolution order: same directory, then relative path, then vault root. Heading anchors (`[[file#heading]]`) are stripped during resolution.

## Writing Style

- Bullets over prose. No preamble.
- Plain markdown with `# Title`. No Obsidian frontmatter.
- Keep notes under ~50 lines. Split if longer.

## After Writing

根索引 `brain/index.md` 由程序生成。增删笔记后核对结果，Hook 未更新时用已安装的 `brain_index.py rebuild` 指向当前项目的 brain 目录。缺少脚本时报告待重建，保留手写内容，只维护主题索引。

## Durability Test

Ask: "Would I include this in a prompt for a *different* task?"

- **Yes** -> write to `brain/`. It's durable knowledge.
- **No, it's plan-specific** -> update the plan's docs instead.
- **No, it's a skill issue** -> propose a patch in its source repository.
- **No, it needs follow-up work** -> file a todo.

## Maintenance

- Delete outdated or subsumed notes.
- Merge overlapping notes before adding new ones.

## Local rules (2026-12-26)

- Memory stays portable and checkable: preferences and profiles in
  exportable formats; when switching tools, import and diff what was
  remembered vs missed before migrating. Private archives stay local;
  an import feature is not a reason to send them out.
