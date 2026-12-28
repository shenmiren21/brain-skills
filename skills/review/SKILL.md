---
name: review
description: "Principle-grounded review of code changes, PRs, or plans. Use when asked to review, critique, or assess quality of work — \"review\", \"review this\", \"code review\", \"check this\". 审查代码。"
---

# Review

Review without editing unless asked. For each significant defect cite the location, trigger, impact, missing guard and earliest reliable check. Distinguish observed failures from hypotheses. Flag tests that would pass with the bug present.

Thorough review grounded in project principles. Review only by default, no code changes; if the user explicitly says fix it too, fix directly.

**Track progress with a task list.** One item per step; mark in-progress at start, done at completion; without a task-list tool, maintain the list in your reply.

## Step 1 — Load Principles

Read the project's mandatory rules once, then follow only applicable links in brain/principles.md. If absent, use available project guidance and state any gaps.

## Step 2 — Determine Scope

Infer what to review from context — the user's message, recent diffs, or referenced plans/PRs. If genuinely ambiguous (nothing to infer), ask.

Auto-detect review mode from change size:
- **BIG CHANGE** (50+ lines changed, 3+ files, or new architecture) — all sections, at most 4 top issues per section
- **SMALL CHANGE** (under those thresholds) — one issue per section

## Step 3 — Gather Context

For **SMALL CHANGE** reviews, read files directly in the main context — delegation overhead exceeds the cost of reading a few files.

For **BIG CHANGE** reviews, delegate independent investigations only when available and worthwhile.

Dispatch exploration subagents (if supported; else explore in sections yourself) to:
- Read the code or plan under review
- Identify dependencies, callers, and downstream effects
- Map relevant types, tests, and infrastructure

Run multiple agents in parallel when investigating independent areas.

## Step 4 — Gather Domain Skills

Check the host’s installed skill list and project-local `.agents/skills/` for any that match the review's domain.

Use only relevant guidance allowed for this task. Never recursively invoke this skill, chain unrelated skills or auto-run manual-only skills. Continue independently when no match exists.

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

When asking the user, label options with question number and letter; recommended option first.

## Step 7 — Verdict

After presenting all issues, give an overall verdict:

- **Accept**: All checks pass, scope clean, tests present and passing.
- **Accept with notes**: Low-severity issues only. List them for optional follow-up.
- **Revise**: High-severity issues found. Include specific actionable feedback — reference the exact file, line context, and principle violated.

## Interaction Rules

- Do not assume priorities on timeline or scale
- Give the verdict (Accept / Accept with notes / Revise) + numbered issues + suggested fixes; do not touch code unless asked, and do not ask another round about it
- Present all sections together, then ask for feedback once at the end
- Per prove-it-works: if something can be tested, note how in the issue description

## Local rules (2026-12-26)

- Evidence layers: label conclusions tested / simulated /
  unverified; screenshot analysis states what is happening, then
  the anomaly, then the next step; uncertainty is labelled, not guessed.
- Numbers carry their caliber: token, usage and performance figures
  state what they include (e.g. cache reuse); generated numbers
  count only after human checking.
- Empirical first: reproduce, then fix, then prove with actual run
  results; multi-agent mutual review without run evidence is not
  verification; spend resources on reproduction and tests first.
