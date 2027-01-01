# 上游更新接口

本仓库的 skills 来自原作者的 GitHub 仓库，本地做了适配改造。
上游代码**不进本仓库**；更新时从原作者仓库拉取、对比、合并。

## 来源

| Skill | 原作者仓库 | 上游路径 | 许可证 |
|---|---|---|---|
| brain / meditate / plan / reflect / review / ruminate | [poteto/brainmaxxing](https://github.com/poteto/brainmaxxing)（Lauren Tan） | `.agents/skills/<skill>/` | MIT |
| how | [poteto/how](https://github.com/poteto/how)（Lauren Tan） | `skills/how/` | MIT |
| create-verification-skill / maintain-verification-skill / why | [cursor/plugins](https://github.com/cursor/plugins)（Lauren Tan / poteto，pstack） | `pstack/skills/<skill>/` | MIT |

## 拉取更新

```sh
sh scripts/fetch-upstream.sh
```

脚本把三个上游仓库拉到 `.upstream-cache/`（已 gitignore，不提交），
逐个 skill 与本地 `skills/` 对比，报告哪些一致、哪些有差异。
差异 = 本地改造 + 上游新更新；逐文件 `diff -u` 看清哪部分是上游新增，
只合并上游新增，保留下面的本地改造。

## 本地改造（合并时保留）

- 不自动搜索/安装外部 skill：只报告缺口，用户批准才装（plan、review）。
- 不写死某个工具的专属工具名和模型 ID：写意图 + 降级方式（全部）。
- 不假设对话记录位置/格式；挖出内容只留本地（ruminate）。
- 通用技能从宿主解析实际安装位置，项目技能位于 `.agents/skills/`；verify 生成器输出 `.agents/skills/verify-<app>/`、功能地图 `references/features/`，对齐已有 verify-cms 结构。
- verify 双技能保留上游 `disable-model-invocation: true`（手动触发）、功能地图示例和 maintain 完整流程；本地只加凭据只记名、隔离实例、证据分层、修复二测、shell/绝对路径规矩。
- 本地新增：`brain/` 骨架、README、本文件、scripts/，上游更新不碰。
- 通用玩法（2026-12-26）：how/plan/review/brain 文末「本地规矩」节，源自 Google 官方 70 条指南筛选，合并上游时保留。
- poteto 经验四条（2026-12-26）：plan（复述目标、目标大胆）/review（empirical、少互审）/how（先补词汇）文末本地规矩追加，源自 poteto 经验清单，合并上游时保留。

## 同步记录

| 日期 | 上游 | 上游提交 | 说明 |
|---|---|---|---|
| 2026-12-25 | poteto/brainmaxxing | ec4d8e4 | 首次登记；brain/reflect 与上游一致，plan/review/ruminate 差异为本地改造 |
| 2026-12-25 | poteto/how | b1ef429 | 首次登记；差异为本地改造 |
| 2026-12-26 | cursor/plugins | 3f7f415 | verify 双技能入库；上游骨架全保留，差异为本地规矩适配 |
| 2026-12-27 | cursor/plugins | main | why 入库；上游原文照收，手动触发保留 |

每次合并上游更新后，在上表加一行（日期、仓库、新提交、合了什么）。

- 能用性修复（2026-12-26）：路径统一 .agents、index 自维护（无 hook）、
  plan 矛盾句删除，合并上游时保留。中文触发词/自检脚本/NOTICE 已按
  维护者要求移除（上游没有的不自加），LICENSE 用上游 MIT。
- 全工具化（2026-12-26，维护者要求）：ruminate 提取脚本支持通用
  JSONL 与 md/txt 转录；hooks/ 通用脚本 + 各工具挂载说明。
- ruminate 多工具适配（2026-12-26）：Codex rollout、Antigravity
  transcript、dsh zstd 解压、auto 自动探测四工具记录目录。
- extract-taste 已删除（2026-12-26，维护者判断用处不大）；
  该次同步时为 poteto 三库的 9 个技能。当前清单以 [README](README.md) 和 `tests/test_runtime.py` 的库存检查为准。

## 后续合并需保留

中文意图提示、四个手动入口、项目隔离、检查前移、故障注入与双平台 Hook。
本地原创技能 optimize 独立维护，不参与三个上游仓库的 10 项对比。
离线对比已有缓存可运行 `sh scripts/fetch-upstream.sh --offline`。
