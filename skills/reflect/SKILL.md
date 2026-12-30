---
name: reflect
description: "复盘本次会话，提炼纠正和经验。用于“记住这点”、reflect、remember this。"
---

# Reflect

只复盘当前项目的本次会话。知识写入项目根目录的 `brain/`。超出授权范围的代码或技能修改只提建议。 中文请求用中文答复。

长期结论记录 `scope`、`status`、`source`、`last_verified` 和原始证据标识。区分明确指令、已核实事实、推断和废弃规则。一次性要求只用于当前任务。相同会话、重复导出和转述只计一次，冲突或过期时先核实，保留适用条件，待确认内容不得作为强制规则。

Use this session only. Skip duplicate or trivial lessons. For a correction identify the escaped invariant and prefer a type, constraint, lint rule or focused test. If implementing, show the same check failing for the intended reason before the fix and passing after. If already fixed, use an isolated copy for a safe negative control or report missing proof. Never revert user edits. Keep shared skill edits and bulk rewrites on a tested branch. Require explicit approval for global replacement, irreversible deletion or publication.

Review the conversation and persist learnings — to `brain/`, to skill files, or as structural enforcement.

## Process

1. Resolve `brain/` from the active project root. Skip links outside this project. Create only missing parts (index.md, principles.md and the plans/, principles/, codebase/ directories under brain/). Preserve existing content. **Read `brain/index.md`** to understand what notes already exist
2. **Scan the conversation** for:
   - Mistakes made and corrections received
   - User preferences and workflow patterns
   - Codebase knowledge gained (architecture, gotchas, patterns)
   - Tool/library quirks discovered
   - Decisions made and their rationale
   - Friction in skill execution, orchestration, or delegation
   - Repeated manual steps that could be automated or encoded
3. **Skip** anything trivial or already captured in existing brain files
4. **Route each learning** to the right destination (see Routing below)
5. 根索引 `brain/index.md` 由程序生成。增删笔记后核对结果，Hook 未更新时用已安装的 `brain_index.py rebuild` 指向当前项目的 brain 目录。缺少脚本时报告待重建，保留手写内容，只维护主题索引。

## Routing

Not everything belongs in the brain. Route each learning to where it will have the most impact.

### Structural enforcement check

Before routing a learning to `brain/`, ask: can this be a lint rule, script, metadata flag, or runtime check? If yes, implement the check when authorized or propose it and skip the brain note.

### Brain files (`brain/`)

Codebase knowledge, principles, gotchas — anything that informs future sessions. This is the default destination. Use these local conventions even if the brain skill is unavailable.

- One topic per file. File name = topic slug.
- Group in directories with index files using `[[wikilinks]]`.
- No inlined content in index files.

### Skill improvements (resolve the installed skill directory from its SKILL.md)

If a learning is about how a specific skill works — its process, prompts, or edge cases — propose a scoped patch against its source repository.

### Backlog items

Follow-up work that can't be done during reflection — bugs, non-trivial rewrites, tooling gaps. File as a todo or backlog item.

## Summary

```
## Reflect Summary
- Brain: [files created/updated, one-line each]
- Skills: [skill files modified, one-line each]
- Structural: [rules/scripts/checks added]
- Todos: [follow-up items filed]
```
