---
name: plan
description: "Break down medium-to-large tasks into phased plans in brain/plans/. Planning only — does not implement. Use for new features, multi-file refactors, or architectural changes — not small fixes. Triggers: \"plan this\", \"break this down\". 制定实施计划。"
---

# Plan
Prioritize project outcomes by explicit constraints, then defaults. For each disputed choice state the tradeoff, baseline, acceptance threshold and cheapest observation that would refute it. Use primary evidence. Mark unknowns instead of inventing targets.

Return a plan only. Skip ceremony for trivial edits. For each material risk identify the smallest safe change, affected paths, earliest reliable check, observable failure, recovery and acceptance evidence. Leave execution to the implementer.

Produce implementation plans grounded in project principles. Write plans to `brain/plans/`. The deliverable is the plan itself; do not change code after writing the plan (scope constraint, not a stop-and-wait).

**Track progress with a task list.** One item per step in the current tool task list; mark in-progress at start, done at completion; without a task-list tool, maintain the list in your reply.

## Step 0 — Triage Complexity

Before running the full planning workflow, assess whether this task actually needs a plan:

**Trivially small (1–2 files, obvious approach):**
Tell the user this task doesn't need a plan and suggest implementing directly without the plan skill. Stop there; whether to implement directly is the user call.

**Needs planning (proceed to Step 1):**
- The change spans 3+ files or introduces new architecture
- There are multiple valid approaches and the user should weigh in
- The task has unclear scope or cross-cutting concerns
- The user explicitly asks for a plan

## Step 1 — Load Principles

If `brain/` is missing in this project, create the skeleton first (create index.md, principles.md and the plans/, principles/, codebase/ directories under brain/). Read the project's mandatory rules once, then follow only applicable links in brain/principles.md. If absent, use available project guidance and state any gaps.

## Step 2 — Define Scope and Constraints

Before exploring the codebase, ask the user to resolve ambiguity (structured question tool if available, else ask in chat):

- What is in scope vs explicitly out of scope?
- Are there constraints (dependencies, platform requirements, existing patterns to preserve)?
- What does "done" look like?

Frame questions with concrete options. If the request is already clear, confirm scope boundaries briefly and move on.

## Step 3 — Explore Context with Subagents

Prefer delegated exploration when available. Keep exploration results concise.

Dispatch exploration subagents (if the tool supports them; else explore in sections yourself) to:
- Read existing code in affected areas
- Identify patterns, conventions, and dependencies
- Map architecture relevant to the change
- Find tests, types, and related infrastructure

Run multiple agents in parallel when investigating independent areas.

## Step 4 — Gather Domain Skills

Check the host’s installed skill list and project-local `.agents/skills/` for any that match the plan's domain. Use only relevant guidance allowed for this task. Never recursively invoke this skill, chain unrelated skills or auto-run manual-only skills. Continue independently when no match exists.

If the plan touches a domain installed skills do **not** cover: report the gap and candidate skill source/maintainer/license only; **never auto-search or install external skills** (supply-chain risk); install only after explicit user approval, and record what was installed.

## Step 5 — Write the Plan

Create the plan directory and files manually:

1. Create `brain/plans/NN-slug-name/overview.md` (or a single file for simple plans)
2. Create phase files as needed
3. Update `brain/plans/index.md` with a link to the new plan

### Phase sizing

- **1 function/type + tests** per phase, or **1 bug fix** — not "one file" or "one component" (too variable)
- **Max 2-3 files touched** per phase when possible
- Use the fewest independently verifiable phases that address the risk.
- If a phase lists >5 test cases or >3 functions, split it

For small plans, a single file at `brain/plans/NN-plan-name.md` is fine.

For plans with 3+ phases, create a directory:

```
brain/plans/42-mvp/
├── overview.md
├── phase-1-scaffold.md
├── phase-2-layout.md
├── phase-3-drawing.md
└── testing.md
```

Non-phase files (like `testing.md`) are fine alongside phases.

### Overview file

Must include:
- **Context** — what problem this solves and why
- **Scope** — what's included, what's explicitly excluded
- **Constraints** — technical, platform, dependency, or pattern constraints
- **Applicable skills** — domain skills from Step 4 (list by name so implementers invoke them)
- **Phases** — ordered links to phase files: `[[plans/42-mvp/phase-1-scaffold]]`
- **Verification** — project-level verification commands

### Phase files

Each phase file must include:
- Back-link: `Back to [[plans/42-mvp/overview]]`
- **Goal** — what this phase accomplishes
- **Changes** — which files are affected and what changes, described at a high level
- **Data structures** — name the key types/schemas before logic, but a one-line sketch is enough — don't write full definitions
- **Verification** — static and runtime checks for this phase (see Step 6)

**Keep plans high-level.** Describe *what* and *why*, not *how* at the code level. A phase should read like a brief to a senior engineer: goals, boundaries, key types, and verification — not code snippets or pseudocode.

Order phases per the sequencing principle: infrastructure and shared types first, features after. Each phase should be independently shippable.

**Skill changes:** If a phase involves creating or updating a skill (a project-local or globally installed skill), the phase must instruct the implementer to follow the skill format conventions in this repo (frontmatter name/description + body) during that phase.

### Redesign check

For changes touching existing code, apply redesign-from-first-principles:
> "If we were building this from scratch with this requirement, what would we build?"

Prefer a focused change. Justify broader redesign with concrete constraints.

### Alternatives check

For architectural decisions, briefly sketch 2-3 approaches in the overview's Constraints section. State which was chosen and why. This prevents premature commitment and documents the design space explored.

## Step 6 — Verification Strategy

Every phase **must** have a verification section with both:

### Static
- Type checking passes
- Linting passes
- Code follows project conventions
- Tests written and passing

### Runtime
- What to test manually (launch the app, exercise the feature path)
- What automated tests to write (unit, integration, e2e)
- Edge cases to cover
- For UI: visual verification via screenshot

Per prove-it-works: "it compiles" is not verification. Every phase must describe how to **prove** the change works.

## Step 7 — Update Plans Index

Update `brain/plans/index.md` with a wikilink to the new plan's overview.

After adding or removing notes, verify brain/index.md. Maintain it manually if the optional hook did not update it.

## Step 8 — Present to User

Summarize the plan: list the phases, scope boundaries, applicable skills, and verification approach.

The plan is done; deliver it. When to execute is the user call; do not ask another round about it.

## Local rules (2026-12-26)

- Project doc protocol: the plan specifies three AGENTS.md sections
  for the target project — Run (commands, shell, absolute paths),
  Verify (what to actually run; a compile pass is not evidence),
  Off-limits (never touch the running instance; credentials by
  env-var name only). Missing sections become a plan step.
- Capture repeated prompts: recurring task prompts become one-click
  skills/templates with placeholders and acceptance criteria,
  not rewritten each time.
- Restate before dispatch: for complex requests, state background,
  concerns and limits, then have the executing agent restate goal,
  acceptance criteria and off-limits in its own words; work starts
  only when the restatement is right. Same for voice-dumped ideas.
- Bold goals, tight acceptance: goals may target multi-x speedups
  or deleting large amounts of code without breaking function,
  forcing architecture-level solutions; reject first drafts and
  minimal-change worship. Production systems and credential
  migrations are exempt from bold goals; acceptance stays strict.
