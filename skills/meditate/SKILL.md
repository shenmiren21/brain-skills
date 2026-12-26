---
name: meditate
description: "审计和整理已有知识库，检查重复、过时内容和失效链接。Audit the brain vault, not chat history. Preview changes first."
---

# Meditate

**Quality bar:** A note earns its place by being **high-signal** (the model would reliably get this wrong without it), **high-frequency** (comes up in most sessions or most tasks of a type), or **high-impact** (getting it wrong causes significant damage or wasted work). Everything else is noise. A lean, precise brain outperforms a comprehensive but bloated one.

## Process

### 1. Build snapshots

使用 Python 3.10+，将 `<skill>` 替换为本技能目录，`<source>` 分别取项目 brain 目录与宿主技能目录。每次使用独立的系统临时目录，输出文件在输入目录外。

`python -X utf8 "<skill>/scripts/snapshot.py" "<source>" "<temp>/brain.md"`

技能目录快照改用 `<temp>/skills.md`。缺少技能目录时只审知识库。缺少 brain 或脚本失败时报告原因，不使用旧文件、不写入。没有 Python 时可直接分批只读检查 Markdown 并标注覆盖范围。完成或中断时清理本次临时文件。

Files are delimited with `=== path/to/file.md ===` headers. Also locate the tool's auto-memory directory if it has one (path depends on the tool; skip if none).

### 2. Auditor (blocking — its report feeds step 3)

默认自行分段完成，独立且允许的任务可委派。 See `references/agents.md` for the full prompt spec. Inputs: brain snapshot, auto-memory path (if any), project instruction file path (AGENTS.md / GEMINI.md / CLAUDE.md, whichever exists).

Audits brain notes, the project instruction file, and auto-memory for staleness, redundancy, low-value content, verbosity, and orphans. Returns a categorized report.

**Early-exit gate:** If the auditor finds fewer than 3 actionable items, skip step 3 and go directly to step 4.

### 3. Reviewer (after auditor completes)

默认自行分段完成，独立且允许的任务可委派。 See `references/agents.md` for the full prompt spec. Inputs: brain snapshot, skills snapshot, auditor report, `brain/principles.md`.

Combines three concerns in a single pass:
- **Synthesis**: Proposes missing wikilinks, flags principle tensions, suggests clarifications.
- **Distillation**: Identifies recurring patterns that reveal unstated principles. New principles must be (1) independent, (2) evidenced by 2+ notes, (3) actionable.
- **Skill review**: Cross-references skills against brain principles. Finds contradictions, missed structural enforcement, redundant instructions.

### 4. Review reports

Present the user with a consolidated summary. See `references/agents.md` for the report format.

### 5. Route skill-specific learnings

Check all reports for findings that belong in skill files, not `brain/`. Propose a minimal diff. Read the skill first to avoid duplication.

### 6. Apply changes

默认只给出变更清单。以下写入和第 7 步仅适用于明确授权的范围。删除、合并、改写前先保存可恢复副本，保留未提交的修改。

- **Outdated notes**: Update or delete
- **Redundant notes**: Merge into the stronger note, delete the weaker
- **Low-value notes**: Delete
- **Verbose notes**: Condense in place
- **New connections**: Add `[[wikilinks]]`
- **Tensions**: Reword to clarify boundaries
- **New principles**: Only from the distillation section, only if genuinely independent. Write brain files and update `brain/principles.md`
- **Merge principles**: Look for principles that are subsets or specific applications of each other — merge the narrower into the broader
- **Project instruction file issues**: Rewrite or delete
- **Stale memories**: Delete or rewrite

### 7. Housekeep

Update `brain/index.md` for any files added or removed.

## Summary

```
## Meditate Summary
- Pruned: [N notes deleted, M condensed, K merged]
- Extracted: [N new principles, with one-line + evidence count each]
- Skill review: [N findings, M applied]
- Housekeep: [state files cleaned]
```
