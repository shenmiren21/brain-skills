---
name: reflect
description: "复盘当前会话，诊断反复纠正的错误。Reflect on this session or diagnose repeated corrections read-only. Use ruminate for history mining."
---

# Reflect

先选择模式。要求分析反复犯错、纠偏或找重复问题时只执行下方诊断。普通会话复盘按 Process 整理，默认只给建议，仅在明确要求保存时按指定范围写入。

## 重复错误诊断（只读）

1. 先看当前会话。按问题范围核对本项目可读的提交、回退、评审记录和规则。无需其他技能、远端或知识库。不得扫描无关会话。
2. 按根因分组。同一事件的多次转述只计一次，至少两次独立事件才标为重复。证据不足时列为单次或待证，不编造次数。
3. 按频率和影响排序。依次考虑消除重复入口、类型约束、静态检查、回归测试和文档。选择最小有效措施，说明更强约束为何不适用。
4. 输出每类错误的证据位置、次数、已有规则、建议与验证设计。用历史失败和正常样例说明预期结果，区分已验证与未验证。
5. 到此结束。诊断中不写入文件、不修改规则、不运行会写入的命令、不提交、不发 PR。后续实施需单独明确授权。

## Process

1. **Read `brain/index.md`** if available. 没有知识库时只给本次复盘建议，不创建目录。任何技能、脚本、约束文件的修改须在用户授权范围内。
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
5. **Update `brain/index.md`** if any brain files were added or removed

## Routing

Not everything belongs in the brain. Route each learning to where it will have the most impact.

### Structural enforcement check

Before routing a learning to `brain/`, ask: can this be a lint rule, script, metadata flag, or runtime check? If yes, propose the structural check and avoid a duplicate note. See `brain/principles/encode-lessons-in-structure.md`.

### Brain files (`brain/`)

Codebase knowledge, principles, gotchas — anything that informs future sessions. This is the default destination. Use the conventions below if brain is unavailable.

- One topic per file. File name = topic slug.
- Group in directories with index files using `[[wikilinks]]`.
- No inlined content in index files.

### Skill improvements (active skill directory)

If a learning is about how a specific skill works — its process, prompts, or edge cases — propose a focused skill edit and apply only if requested.

### Backlog items

Follow-up work that can't be done during reflection — bugs, non-trivial rewrites, tooling gaps. List as a suggested follow-up in the reply.

## Summary

```
## Reflect Summary
- Brain: [files created/updated, one-line each]
- Skills: [skill files modified, one-line each]
- Structural: [rules/scripts/checks added]
- Todos: [follow-up items filed]
```
