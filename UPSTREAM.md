# 上游更新接口

本仓库的 skills 来自原作者的 GitHub 仓库，本地做了适配改造。
上游代码**不进本仓库**；更新时从原作者仓库拉取、对比、合并。

## 来源

| Skill | 原作者仓库 | 上游路径 | 许可证 |
|---|---|---|---|
| brain / meditate / plan / reflect / review / ruminate | [poteto/brainmaxxing](https://github.com/poteto/brainmaxxing)（Lauren Tan） | `.agents/skills/<skill>/` | MIT |
| how | [poteto/how](https://github.com/poteto/how)（Lauren Tan） | `skills/how/` | MIT |
| extract-taste / create-design-md | [ibelick/skills](https://github.com/ibelick/skills)（Julien Thibeaut） | `skills/<skill>/` | MIT |
| create-verification-skill / maintain-verification-skill / blast-radius / tdd | [cursor/plugins](https://github.com/cursor/plugins)（Lauren Tan / poteto，pstack） | `pstack/skills/<skill>/` | MIT |

## 拉取更新

```sh
sh scripts/fetch-upstream.sh
```

脚本把四个上游仓库拉到 `.upstream-cache/`（已 gitignore，不提交），
逐个 skill 与本地 `skills/` 对比，报告哪些一致、哪些有差异。
差异 = 本地改造 + 上游新更新；逐文件 `diff -u` 看清哪部分是上游新增，
只合并上游新增，保留下面的本地改造。

## 本地改造（合并时保留）

- 不自动搜索/安装外部 skill：只报告缺口，用户批准才装（plan、review）。
- 不写死某个工具的专属工具名和模型 ID：写意图 + 降级方式（全部）。
- 不假设对话记录位置/格式；挖出内容只留本地（ruminate）。
- skills 路径用 `.agent/skills/`（反重力 workspace 约定）；verify 生成器输出 `.agents/skills/verify-<app>/`、功能地图 `references/features/`，对齐已有 verify-cms 结构。
- verify 双技能保留上游 `disable-model-invocation: true`（手动触发）、功能地图示例和 maintain 完整流程；本地只加凭据只记名、隔离实例、证据分层、修复二测、shell/绝对路径规矩。
- 本地新增：`brain/` 骨架、README、本文件、scripts/，上游更新不碰。
- 通用玩法（2026-12-26）：how/plan/review/brain 文末「本地规矩」节，源自 Google 官方 70 条指南筛选，合并上游时保留。
- poteto 经验四条（2026-12-26）：plan（复述目标、目标大胆）/review（empirical、少互审）/how（先补词汇）文末本地规矩追加，源自 poteto 经验清单，合并上游时保留。

- blast-radius、tdd 保留手动调用。保留中文触发说明、只读分析、单 Agent 顺序检查、隔离数据和按请求区分补测试与修复。
- create-design-md 只读采集，不自动下载 CLI，缺工具时区分草稿与已验证输出。三个目录均保留上游 MIT LICENSE，更新时核对原仓库 ibelick/skills 的 LICENSE 和 cursor/plugins 的 pstack/LICENSE。

## 同步记录

| 日期 | 上游 | 上游提交 | 说明 |
|---|---|---|---|
| 2026-12-25 | poteto/brainmaxxing | ec4d8e4 | 首次登记；brain/reflect 与上游一致，plan/review/ruminate 差异为本地改造 |
| 2026-12-25 | poteto/how | b1ef429 | 首次登记；差异为本地改造 |
| 2026-12-25 | ibelick/skills | 301548b | 首次登记；extract-taste 与上游一致 |
| 2026-12-26 | cursor/plugins | 3f7f415 | verify 双技能入库；上游骨架全保留，差异为本地规矩适配 |
| 2026-12-26 | cursor/plugins | 3f7f415 | 引入 blast-radius、tdd 并适配单 Agent 和本地执行边界 |
| 2026-12-26 | ibelick/skills | 301548b | 引入 create-design-md 并适配离线环境 |

每次合并上游更新后，在上表加一行（日期、仓库、新提交、合了什么）。
