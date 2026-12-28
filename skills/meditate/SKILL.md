---
name: meditate
description: "Audit and evolve the brain vault — prune outdated content, discover cross-cutting principles, review skills for structural encoding opportunities. Triggers: \"meditate\", \"audit the brain\". 审计知识库。"
---

# Meditate

Run for a requested vault audit, not on routine task completion. Identify rules already enforced by checks, stale claims and duplicates. Preserve rationale and verify links before pruning. Propose an executable check for recurring failures. Keep shared skill edits and bulk rewrites on a tested branch. Require explicit approval for global replacement, irreversible deletion or publication.

**Quality bar:** A note earns its place by being **high-signal** (the model would reliably get this wrong without it), **high-frequency** (comes up in most sessions or most tasks of a type), or **high-impact** (getting it wrong causes significant damage or wasted work). Everything else is noise. A lean, precise brain outperforms a comprehensive but bloated one.

## Process

### 1. Prepare the project and build snapshots

Resolve PROJECT_ROOT from the active workspace and SKILL_DIR from this loaded
SKILL.md, even when installed globally. Use absolute paths. Before snapshotting,
create missing project brain/{plans,codebase,principles} directories and missing
brain/index.md and brain/principles.md with headings. Preserve existing files.
Create RUN_DIR with Python tempfile.mkdtemp() outside both sources, unique to this run.
Set SKILLS_ROOT to the installed skills collection containing this skill. If only
this skill is accessible, use SKILL_DIR and report the limited review scope.
Use Python 3.9+ (Windows: py -3). Substitute the resolved paths below.

```bash
python3 "$SKILL_DIR/scripts/snapshot.py" "$PROJECT_ROOT/brain" "$RUN_DIR/brain-snapshot.md"
python3 "$SKILL_DIR/scripts/snapshot.py" "$SKILLS_ROOT" "$RUN_DIR/skills-snapshot.md"
```

Stop on failure. Pass actual snapshot paths to reviewers. Remove only this run’s temporary directory on exit, including early exits.

Files are delimited with `=== path/to/file.md ===` headers. Also locate the tool's auto-memory directory if it has one (path depends on the tool; skip if none).

### 2. Auditor (blocking — its report feeds step 3)

Spawn a general-purpose subagent (or run the audit yourself in sections if subagents are unavailable). See `references/agents.md` for the full prompt spec. Inputs: brain snapshot, auto-memory path (if any), project instruction file path (AGENTS.md / GEMINI.md / CLAUDE.md, whichever exists).

Audits brain notes, the project instruction file, and auto-memory for staleness, redundancy, low-value content, verbosity, and orphans. Returns a categorized report.

**Early-exit gate:** If the auditor finds fewer than 3 actionable items, skip step 3 and go directly to step 4.

### 3. Reviewer (after auditor completes)

Spawn one general-purpose subagent (or do it yourself if unavailable). See `references/agents.md` for the full prompt spec. Inputs: brain snapshot, skills snapshot, auditor report, `brain/principles.md`.

Combines three concerns in a single pass:
- **Synthesis**: Proposes missing wikilinks, flags principle tensions, suggests clarifications.
- **Distillation**: Identifies recurring patterns that reveal unstated principles. New principles must be (1) independent, (2) evidenced by 2+ notes, (3) actionable.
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

Update `brain/index.md` for any files added or removed.

## Summary

```
## Meditate Summary
- Pruned: [N notes deleted, M condensed, K merged]
- Extracted: [N new principles, with one-line + evidence count each]
- Skill review: [N findings, M applied]
- Housekeep: [state files cleaned]
```
