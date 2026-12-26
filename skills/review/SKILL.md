---
name: review
description: >-
  Principle-grounded review of code changes, PRs, or plans. Use when asked to review, critique,
  or assess quality of work — "review", "review this", "code review", "check this".
---

# Review

Thorough review grounded in project principles. 默认只评审、不改代码；若我明确说「顺手改掉」，就直接改。

**用任务清单跟踪进度。** 用当前工具（反重力）的任务清单为每一步建一项，开始时标进行中、完成时标完成；没有任务清单工具时在回复里维护一份清单。

## Step 1 — Load Principles

Read `brain/principles.md`. Follow every `[[wikilink]]` and read each linked principle file. These principles govern review judgments — refer back to them when evaluating issues.

读 `brain/principles.md` 及其 wikilink（不要凭记忆复述原则——它会变）。

## Step 2 — Determine Scope

Infer what to review from context — the user's message, recent diffs, or referenced plans/PRs. If genuinely ambiguous (nothing to infer), ask.

Auto-detect review mode from change size:
- **BIG CHANGE** (50+ lines changed, 3+ files, or new architecture) — all sections, at most 4 top issues per section
- **SMALL CHANGE** (under those thresholds) — one issue per section

## Step 3 — Gather Context

For **SMALL CHANGE** reviews, read files directly in the main context — delegation overhead exceeds the cost of reading a few files.

For **BIG CHANGE** reviews, delegate exploration to subagents via the `Task` tool.

派探索子 agent（当前工具支持子 agent 时；不支持就自己分段探索）去：
- Read the code or plan under review
- Identify dependencies, callers, and downstream effects
- Map relevant types, tests, and infrastructure

Run multiple agents in parallel when investigating independent areas.

## Step 4 — Gather Domain Skills

Check installed skills (`.agent/skills/`) for any that match the review's domain.

**Invoke matched skills now** — read their output and use domain guidance to inform your review.

For domains not covered by installed skills: only report the gap — **do not automatically search for or install external skills** (supply-chain risk); install only after the user explicitly approves, and record what was installed.

## Step 5 — Assessment Pipeline

Work through all sections in order. For each section, check against loaded principles.

### 1. Scope Check

If the review targets work against a plan phase:
- Read the plan phase that was assigned.
- Run `git diff --stat` and `git log --oneline` for the relevant commits.
- Flag files changed outside the plan phase's stated scope as scope violations.

If no plan phase applies, skip this subsection.

### 2. Architecture
- System design and component boundaries
- Dependency graph and coupling
- Data flow patterns and bottlenecks
- Security architecture (auth, data access, API boundaries)

### 3. Code Quality
- Code organization and module structure
- DRY violations — be aggressive
- Error handling patterns and missing edge cases (call out explicitly)
- Over-engineering or under-engineering relative to principles; consider redesign-from-first-principles
- Technical debt hotspots

### 4. Tests
- Coverage gaps (unit, integration, e2e)
- Test quality and assertion strength
- Missing edge case coverage — be thorough
- Untested failure modes and error paths
- New behavior must have new tests. Tests must assert outcomes, not implementation details.

### 5. Performance
- N+1 queries and database access patterns
- Memory-usage concerns
- Caching opportunities
- Slow or high-complexity code paths

### Principle Compliance

For each changed file, check against loaded principles. Common violations:
- Bolted-on changes instead of redesign (redesign-from-first-principles)
- Missing verification (prove-it-works)
- Unnecessarily added complexity (subtract-before-you-add)

## Step 6 — Issue Format

**NUMBER** each issue (1, 2, 3...). For every issue:

- Describe the problem concretely with file and line references
- Assign severity: **high** (blocks acceptance), **medium** (worth fixing, multiple may block), **low** (style/minor)
- Present 2–3 options with **LETTERS** (A, B, C), including "do nothing" where reasonable
- For each option: implementation effort, risk, impact on other code, maintenance burden
- Give a recommended option and why, mapped to principles
- Ask whether the user agrees or wants a different direction

### Severity Guide

- **high**: Incorrect behavior, missing tests for new behavior, scope violation on core files, principle violation that changes architecture.
- **medium**: Worth fixing but not blocking on its own. Multiple mediums may trigger rejection.
- **low**: Style, documentation, minor improvements. Note but don't block on these.

向用户提问时，每个选项标问题编号和选项字母，推荐项放第一。

## Step 7 — Verdict

After presenting all issues, give an overall verdict:

- **Accept**: All checks pass, scope clean, tests present and passing.
- **Accept with notes**: Low-severity issues only. List them for optional follow-up.
- **Revise**: High-severity issues found. Include specific actionable feedback — reference the exact file, line context, and principle violated.

## Interaction Rules

- Do not assume priorities on timeline or scale
- 给出结论（Accept / Accept with notes / Revise）+ 编号问题 + 建议改法；除非我要求，否则不动代码，也不需要为此再问一轮
- Present all sections together, then ask for feedback once at the end
- Per prove-it-works: if something can be tested, note how in the issue description

## 本地规矩（通用玩法，2026-12-26）

- 证据分层：评审结论标实测 / 模拟 / 未验证；截图分析先说在干什么、
  再指异常、最后给下一步，不确定的标未验证不猜。
- 数字带口径：token、用量、性能数字必须注明统计口径
  （如含缓存复用），生成稿里的数字人工核过才算数。
- empirical 实证优先：结论先复现、后修改、再用实际运行结果证明；
  没有运行证据的多 agent 互审不算验证，资源优先投复现与测试。
- 恢复先对账：推送、合并、发送等有副作用的操作失败后，先查真实
  状态（是否已生效）再决定重试，不盲目重跑，防重复执行。
- 失败分两类：环境故障（网络、权限、限流）与任务失败分开报告、
  分开处理；环境故障不许靠改代码「修复」，任务失败不许靠重试蒙混。
