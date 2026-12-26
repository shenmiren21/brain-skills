---
name: plan
description: >-
  Break down medium-to-large tasks into phased plans in brain/plans/. Planning only — does not
  implement. Use for new features, multi-file refactors, or architectural changes — not small
  fixes. Triggers: "plan this", "break this down".
---

# Plan

Produce implementation plans grounded in project principles. Write plans to `brain/plans/`. 交付物是计划本身；计划写完不要顺手改代码（这是范围约束，不是要你停下等我）。

**用任务清单跟踪进度。** 用当前工具（反重力）的任务清单为每一步建一项，开始时标进行中、完成时标完成；没有任务清单工具时在回复里维护一份清单。

## Step 0 — Triage Complexity

Before running the full planning workflow, assess whether this task actually needs a plan:

**Trivially small (1–2 files, obvious approach):**
Tell the user this task doesn't need a plan and suggest implementing directly without the plan skill. 到此为止，是否直接实现由我决定。

**Needs planning (proceed to Step 1):**
- The change spans 3+ files or introduces new architecture
- There are multiple valid approaches and the user should weigh in
- The task has unclear scope or cross-cutting concerns
- The user explicitly asks for a plan

## Step 1 — Load Principles

Read `brain/principles.md`. Follow every `[[wikilink]]` and read each linked principle file. These principles govern all plan decisions — refer back to them throughout.

读 `brain/principles.md` 及其 wikilink（不要凭记忆复述原则——它会变）。

## Step 2 — Define Scope and Constraints

探索代码库之前，先向用户提问消除歧义（有结构化提问工具就用，没有就直接在对话里问）：

- What is in scope vs explicitly out of scope?
- Are there constraints (dependencies, platform requirements, existing patterns to preserve)?
- What does "done" look like?

Frame questions with concrete options. If the request is already clear, confirm scope boundaries briefly and move on.

## Step 3 — Explore Context with Subagents

**Always** delegate exploration to subagents via the `Task` tool. Never do large-scale codebase exploration in the main context.

派探索子 agent（当前工具支持子 agent 时；不支持就自己分段探索）去：
- Read existing code in affected areas
- Identify patterns, conventions, and dependencies
- Map architecture relevant to the change
- Find tests, types, and related infrastructure

Run multiple agents in parallel when investigating independent areas.

## Step 4 — Gather Domain Skills

Check installed skills (`.agent/skills/`) for any that match the plan's domain. **Invoke matched skills** — read their output and incorporate domain guidance into the plan.

如果计划涉及已装 skills **未覆盖**的领域：只报告缺口和候选 skill 的来源/维护者/许可证，**不要自动搜索或安装外部 skill**（供应链风险）；用户明确批准后才安装，并记录装了什么。

## Step 5 — Write the Plan

Create the plan directory and files manually:

1. Create `brain/plans/NN-slug-name/overview.md` (or a single file for simple plans)
2. Create phase files as needed
3. Update `brain/plans/index.md` with a link to the new plan

### Phase sizing

- **1 function/type + tests** per phase, or **1 bug fix** — not "one file" or "one component" (too variable)
- **Max 2-3 files touched** per phase when possible
- **Prefer 8-10 small phases** over 3-4 large ones — small phases keep future options open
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

**Skill changes:** If a phase involves creating or updating a skill (any file in `.agent/skills/` or `.agent/skills/`), the phase must instruct the implementer to follow the skill format conventions in this repo (frontmatter name/description + body) during that phase.

### Redesign check

For changes touching existing code, apply redesign-from-first-principles:
> "If we were building this from scratch with this requirement, what would we build?"

Don't bolt changes onto existing designs — redesign holistically.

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

Do NOT edit `brain/index.md` — the auto-index hook maintains it automatically.

## Step 8 — Present to User

Summarize the plan: list the phases, scope boundaries, applicable skills, and verification approach. Ask the user to review the plan files in `brain/plans/`.

计划已完成，交付即可。何时执行由我决定，不需要为此再问一轮。

## 本地规矩（通用玩法，2026-12-26）

- 项目文档协议：计划里为目标项目指定 AGENTS.md 三段——运行（命令、
  shell、绝对路径）、验证（实跑什么、编译通过不算证据）、禁区
  （不碰正在运行的实例、凭据只记环境变量名）。缺失时列为计划一步。
- 常用提示词沉淀：重复出现的任务提示词存成一键技能/模板，
  不每次重写；模板里留占位符和验收口径。
- 派活前复述目标：复杂需求先完整说明背景、顾虑与限制，再让
  执行 agent 用自己的话复述目标、验收口径和禁区，复述对了才开工；
  语音一次讲完想法时同样先复述确认，再执行。
- 目标大胆、验收收紧：目标可定到提速数倍、删减大量代码不坏功能，
  逼出架构级方案，不接受第一版、不迷信最小改动；但生产系统与
  凭据迁移类任务不放开目标，验收口径始终严格客观。
- 审批绑定版本：批准只对被审的那个具体版本有效；内容改动后
  重新呈现、重新批准，不拿旧批准套新内容。
- 脚本化与技能优先：确定性步骤优先写成脚本，不用模型硬算；
  重复性方法优先沉淀为技能，不轻易开常驻 bot。
