---
name: review
description: "审查代码、变更或方案，主动找反例，区分缺陷、风险和建议。Review code, diffs or plans. Default to read-only. Use how for explanation alone."
---

# Review

Thorough review grounded in project principles. 默认只评审。仅在用户明确授权时修复。

多阶段任务用简短清单跟踪进度，简单任务直接给结果。

## Step 1 — Load Principles

有 `brain/principles.md` 时读取相关原则与链接。缺失时按项目文档、现有代码和测试判断，说明限制，不臆造原则。

## Step 2 — Determine Scope

Infer what to review from context — the user's message, recent diffs, or referenced plans/PRs. If genuinely ambiguous (nothing to infer), ask.

Auto-detect review mode from change size:
- **BIG CHANGE** (50+ lines changed, 3+ files, or new architecture) — all sections, summarize related issues without omitting blockers
- **SMALL CHANGE** (under those thresholds) — prioritize the most consequential findings; no quota

## Step 3 — Gather Context

For **SMALL CHANGE** reviews, read files directly in the main context — delegation overhead exceeds the cost of reading a few files.

默认单人分段检查以下内容。仅当任务复杂、各部分独立且宿主允许时才并行。
- Read the code or plan under review
- Identify dependencies, callers, and downstream effects
- Map relevant types, tests, and infrastructure

## Step 4 — Gather Domain Skills

按需读取宿主已安装的领域说明。排除自身、调用链上的技能和手动触发技能。不要启动写入或递归调用。

For domains not covered by installed skills: only report the gap — **do not automatically search for or install external skills** (supply-chain risk); install only after the user explicitly approves, and record what was installed.

## Step 5 — Assessment Pipeline

Work through all sections in order. For each section, check against loaded principles.

### 1. Scope Check

If the review targets work against a plan phase:
- Read the plan phase that was assigned.
- Run `git diff --stat` and `git log --oneline` for the relevant commits.
- Check out-of-scope changes against approved scope updates and required supporting files before reporting a violation.

If no plan phase applies, skip this subsection.

### 2. Architecture
- System design and component boundaries
- Dependency graph and coupling
- Data flow patterns and bottlenecks
- Security architecture (auth, data access, API boundaries)

### 3. Code Quality
- Code organization and module structure
- Duplication that causes observable divergence or maintenance risk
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

## Step 6 — 反向审查

报告前逐项尝试推翻自己的判断。默认由当前审查者执行，不依赖额外技能或模型。

1. **明确预期**。记录任务范围、适用版本和可观察结果，引用需求、契约或测试。找不到依据时标明假设，不把个人偏好写成要求。
2. **找反例**。沿真实入口检查调用方、兼容约定、配置开关、边界校验、历史决策和已有测试。提出最可能让原判断不成立的解释，写明查到了什么。仅有设计意图不能排除实际故障。
3. **最小验证**。在隔离环境选一个触发样例和一个正常对照，比较预期与实际。复跑关键失败，排除环境、过期数据和错误版本。不得改工作树、使用正式数据或触发外部写入。无法安全执行时只读分析，列明未验证项。
4. **处理反证**。已被推翻的候选从问题列表移除。部分成立时缩小到实际触发条件。相同根因合并。若用户特别关心某项，可在“已排除”简述依据。无发现也是有效结果。

### 分类

- **已确认缺陷**：明确违反约定，且可重复实测，或有可逐步核查的确定性静态证据。静态证据必须说明入口、可达条件和矛盾点，不能写成已实测。
- **潜在风险**：存在具体失败路径，但关键条件、意图或结果尚未证实。说明缺口和最小验证办法。模拟结果本身不能证明真实环境受影响。
- **优化建议**：现有行为符合约定，仍有可说明的改善收益。不得因建议或纯风格偏好阻断验收。

## Step 7 — 报告与结论

先概括审查范围和结论，再按影响排序。每项给出编号、分类、严重度、证据类型（实测 / 静态 / 模拟 / 未验证）、文件位置、触发条件、预期与实际、反证检查及下一步。实测附命令和关键输出，敏感信息脱敏。缺少证据时不编造结果。

- **Accept**：范围内必要检查通过，无待处理问题。
- **Accept with notes**：无已确认的阻断缺陷，存在非阻断问题或验证缺口。若关键验证受阻，暂缓给出 Accept 或 Accept with notes，明确写“验收待验证”。
- **Revise**：有已确认且阻断验收的问题。说明影响、最小修复和回归验证办法。

结尾列出未覆盖范围。仅在确有取舍时比较方案，无需每项都请求确认。只读审查不修改代码。若用户另外授权修复，先记录证据，修复后复跑原样例和正常对照。

## 本地规矩（通用玩法，2026-12-26）

- 截图分析先说在干什么、
  再指异常、最后给下一步，不确定的标未验证不猜。
- 数字带口径：token、用量、性能数字必须注明统计口径
  （如含缓存复用），生成稿里的数字人工核过才算数。
- empirical 实证优先：获准修复时先复现、后修改，再用实际运行结果证明。
  没有运行证据的多 agent 互审不算验证，资源优先投复现与测试。
