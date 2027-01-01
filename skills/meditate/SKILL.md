---
name: meditate
description: "审计项目知识库，检查重复、过期、孤立笔记，支持只读审计、meditate、audit the brain。"
---

# Meditate

只读审计的输出限于事实、风险和待核实事项。禁止给出删除、清理或归档建议。标题、短标记、项目标识可能承担隔离或自动化校验用途，即使内容很短也须保留。仅在明确请求清理且有用途终止证据时提出移除候选，列明引用核查结果并等待人工批准。

只读审计跳过快照和全部写操作。逐项核对根索引、主题索引（包括普通路径条目）、正文引用、反链和笔记用途。索引可达但缺少反链时报告缺少反链，不能据此判定孤立或建议删除。没有日期证据时标明时效未知。

只审计当前项目的 `brain/`，按需审查明确指定的技能。默认自行按顺序完成下列只读分析，仅在授权且宿主支持时委派。 中文请求用中文答复。

长期结论记录 `scope`、`status`、`source`、`last_verified` 和原始证据标识。区分明确指令、已核实事实、推断和废弃规则。一次性要求只用于当前任务。相同会话、重复导出和转述只计一次，冲突或过期时先核实，保留适用条件，待确认内容不得作为强制规则。

Run for a requested vault audit, not on routine task completion. Identify rules already enforced by checks, stale claims and duplicates. Preserve rationale and verify links before pruning. Propose an executable check for recurring failures. Keep shared skill edits and bulk rewrites on a tested branch. Require explicit approval for global replacement, irreversible deletion or publication.

**Quality bar:** A note earns its place by being **high-signal** (the model would reliably get this wrong without it), **high-frequency** (comes up in most sessions or most tasks of a type), or **high-impact** (getting it wrong causes significant damage or wasted work). Everything else is noise. A lean, precise brain outperforms a comprehensive but bloated one.

## Process

### 1. Prepare the project and build snapshots

从活动工作区确定 `PROJECT_ROOT`，从实际加载的 `SKILL.md` 所在目录确定 `SKILL_DIR`。下文 `references/` 相对 `SKILL_DIR` 解析。检查实际路径，若 `brain/` 或待写文件经链接指向项目外，停止该项并报告。仅补齐缺失的 `brain/index.md`、`brain/principles.md` 和 `brain/` 下的 `plans/`、`codebase/`、`principles/`，保留已有内容。用 Python 3.9+ 的 `tempfile.mkdtemp()` 在源目录之外创建本次专用的 `RUN_DIR`。

将上述变量设置为绝对路径，按当前 shell 选择一组命令。默认用本技能目录生成第二份快照，只有用户指定了审计范围才将第二条命令的源目录换成指定技能目录。不要扫描安装目录的其他技能。

```sh
python3 "$SKILL_DIR/scripts/snapshot.py" "$PROJECT_ROOT/brain" "$RUN_DIR/brain-snapshot.md"
python3 "$SKILL_DIR/scripts/snapshot.py" "$SKILL_DIR" "$RUN_DIR/skills-snapshot.md"
```

```powershell
py -3 "$SKILL_DIR/scripts/snapshot.py" "$PROJECT_ROOT/brain" "$RUN_DIR/brain-snapshot.md"
py -3 "$SKILL_DIR/scripts/snapshot.py" "$SKILL_DIR" "$RUN_DIR/skills-snapshot.md"
```

每条命令后检查退出码，失败即停止。快照以 `=== path/to/file.md ===` 分隔。向审查者提供实际快照路径。只有能确认属于当前项目且在授权范围内时才读取项目记忆，跳过全局和归属不明的记忆。无论成功、失败或提前结束，都只清理本次临时目录。

### 2. Auditor (blocking — its report feeds step 3)

Spawn a general-purpose subagent (or run the audit yourself in sections if subagents are unavailable). See `references/agents.md` for the full prompt spec. Inputs: brain snapshot, auto-memory path (if any), project instruction file path (AGENTS.md / GEMINI.md / CLAUDE.md, whichever exists).

Audits brain notes, the project instruction file, and auto-memory for staleness, redundancy, low-value content, verbosity, and orphans. Returns a categorized report.

**Early-exit gate:** If the auditor finds fewer than 3 actionable items, skip step 3 and go directly to step 4.

### 3. Reviewer (after auditor completes)

Spawn one general-purpose subagent (or do it yourself if unavailable). See `references/agents.md` for the full prompt spec. Inputs: brain snapshot, skills snapshot, auditor report, `brain/principles.md`.

Combines three concerns in a single pass:
- **Synthesis**: Proposes missing wikilinks, flags principle tensions, suggests clarifications.
- **Distillation**: Identifies recurring patterns that reveal unstated principles. New principles must be (1) independent, (2) evidenced by 2+ notes with distinct original sources, (3) actionable.
- **Skill review**: Cross-references skills against brain principles. Finds contradictions, missed structural enforcement, redundant instructions.

### 4. Review reports

Present the user with a consolidated summary. See `references/agents.md` for the report format.

### 5. Route skill-specific learnings

Check all reports for findings that belong in skill files, not `brain/`. Propose a scoped change in the skill source repository. Read the skill first to avoid duplication.

### 6. Apply changes

Apply recoverable single-note changes in the active project only. Stage bulk changes on a branch. Report the diff. Treat external memory and global instructions as read-only.

- **Outdated notes**: Update or delete
- **Redundant notes**: Merge into the stronger note, delete the weaker
- **Low-value notes**: Delete
- **Verbose notes**: Condense in place
- **New connections**: Add `[[wikilinks]]`
- **Tensions**: Reword to clarify boundaries
- **New principles**: Only from the distillation section, only if genuinely independent. Write brain files and update `brain/principles.md`
- **Merge principles**: Look for principles that are subsets or specific applications of each other — merge the narrower into the broader
- **Project instruction file issues**: Propose a reviewed patch
- **Stale memories**: Report suggested corrections only

### 7. Housekeep

根索引 `brain/index.md` 由程序生成。增删笔记后核对结果，Hook 未更新时用已安装的 `brain_index.py rebuild` 指向当前项目的 brain 目录。缺少脚本时报告待重建，保留手写内容，只维护主题索引。

## Summary

```
## Meditate Summary
- Pruned: [N notes deleted, M condensed, K merged]
- Extracted: [N new principles, with one-line + evidence count each]
- Skill review: [N findings, M applied]
- Housekeep: [state files cleaned]
```
