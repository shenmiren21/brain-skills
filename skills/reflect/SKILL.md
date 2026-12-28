---
name: reflect
description: "Reflect on the conversation and update the brain. Use when wrapping up, after mistakes or corrections, or when significant codebase knowledge was gained. Triggers: \"reflect\", \"remember this\". 复盘本次会话。"
---

# Reflect

Use this session only. Skip duplicate or trivial lessons. For a correction identify the escaped invariant and prefer a type, constraint, lint rule or focused test. If implementing, show the same check failing for the intended reason before the fix and passing after. If already fixed, use an isolated copy for a safe negative control or report missing proof. Never revert user edits. Keep shared skill edits and bulk rewrites on a tested branch. Require explicit approval for global replacement, irreversible deletion or publication.

Review the conversation and persist learnings — to `brain/`, to skill files, or as structural enforcement.

## Process

1. If `brain/` is missing in this project, create the skeleton first (create index.md, principles.md and the plans/, principles/, codebase/ directories under brain/). **Read `brain/index.md`** to understand what notes already exist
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

Before routing a learning to `brain/`, ask: can this be a lint rule, script, metadata flag, or runtime check? If yes, encode it structurally and skip the brain note. See `brain/principles/encode-lessons-in-structure.md`.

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
