# Brain Skills

一套以 `brain/` 知识库为核心的 agent 工作流 skills，适配反重力（Antigravity）等支持
Agent Skills 的工具，不写死模型、不写死某个工具的专属工具名。

## 组成

| Skill | 用途 |
|---|---|
| `brain` | 知识库地基：`brain/` 目录结构、索引、wikilink、写入门槛 |
| `reflect` | 单次会话收尾：把教训分流到 brain / skill 文件 / 结构化约束 |
| `meditate` | 定期审计整个 brain：剪过期、合并重复、提炼原则 |
| `ruminate` | 挖历史对话记录，找没沉淀的模式（先确认记录位置与格式） |
| `plan` | 中大型任务分阶段计划，写到 `brain/plans/`，只计划不实现 |
| `review` | 基于 `brain/principles.md` 的原则对照评审，默认只评审不改代码 |
| `how` | 解释代码库架构；复杂问题派探索子 agent，可选多视角 critic 评审 |
| `extract-taste` | 把视觉参考（网站/图片/视频/app）提炼成可构建的 taste canvas |
| `create-verification-skill` | 给项目生成专属 verify 技能：功能地图 + 实跑证据（手动触发） |
| `maintain-verification-skill` | 维护 verify 技能与功能地图：对账、实跑、只出已证明的修正（手动触发） |

## 安装（反重力 Antigravity）

把 `skills/` 下各目录拷到项目的 `.agents/skills/`（workspace 级），
把 `brain/` 拷到项目根目录。之后在对话里说触发词即可，如
「复盘」「审计知识库」「计划一下」「评审一下」。

装完自检：`python3 scripts/check-skills.py` 全绿；
再在对话里说「计划一下」应触发 plan、「评审一下」应触发 review，
且 plan 写入 `brain/plans/` 并自行更新 `brain/index.md`
（本仓库无 auto-index hook，索引由触碰 brain/ 的 skill 维护）。

## 安全约定

- 不自动搜索/安装外部 skill（供应链风险）；缺领域 skill 时只报告，
  用户明确批准后才安装，并记录装了什么。
- ruminate 挖出的内容可能含敏感信息，只留本地，不外发。

## 说明

- `extract-taste/canvas/annotate.js` 为 @neueface/annotate（MIT）。
- 来源与权利见 [NOTICE.md](NOTICE.md)：上游均为 MIT，本地改造为维护者所作。

上游更新见 [UPSTREAM.md](UPSTREAM.md)：运行 `sh scripts/fetch-upstream.sh` 从原作者仓库拉取对比，上游代码不进本仓库。

## 通用玩法（2026-12-26 并入各 skill）

源自 Google 官方 2026 年 70 条技巧指南，按通用性筛出并落到对应 skill：

| 玩法 | 落点 |
|---|---|
| 只喂相关段落、结论带出处 | `how` |
| 敏感内容先本地筛（打码、不复述） | `how` |
| 项目文档协议 AGENTS.md 三段（运行/验证/禁区） | `plan` |
| 常用提示词存一键技能/模板 | `plan` |
| 证据分层、截图分析三段式 | `review` |
| 数字带口径、生成稿人工核数 | `review` |
| 记忆可导出、导入先对照测试、私人档案本地 | `brain` |
| 复述目标、目标大胆验收收紧、少做无证据互审、empirical、先补词汇（poteto 经验清单，2026-12-26） | `plan` / `review` / `how` |
| 多智能体 + skills 点名触发 | 全部（verify 双技能手动触发） |
