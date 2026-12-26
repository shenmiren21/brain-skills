# 上游更新接口

本仓库的 skills 来自原作者的 GitHub 仓库，本地做了适配改造。
上游代码**不进本仓库**；更新时从原作者仓库拉取、对比、合并。

## 来源

| Skill | 原作者仓库 | 上游路径 | 许可证 |
|---|---|---|---|
| brain / meditate / plan / reflect / review / ruminate | [poteto/brainmaxxing](https://github.com/poteto/brainmaxxing)（Lauren Tan） | `.agents/skills/<skill>/` | MIT |
| how | [poteto/how](https://github.com/poteto/how)（Lauren Tan） | `skills/how/` | MIT |
| extract-taste / create-design-md | [ibelick/skills](https://github.com/ibelick/skills)（Julien Thibeaut） | `skills/<skill>/` | MIT |
| create-verification-skill / maintain-verification-skill / blast-radius / tdd / why | [cursor/plugins](https://github.com/cursor/plugins)（Lauren Tan / poteto，pstack） | `pstack/skills/<skill>/` | MIT |

## 拉取更新

使用 Git 和 Python 3.10+。原 sh 入口保留。Windows 可直接运行 Python 入口。

```sh
python -X utf8 scripts/upstream.py
python -X utf8 scripts/upstream.py --offline
```

第一条在 .upstream-cache 中获取四个上游的最新 HEAD 与登记基线，仅更新缓存引用，不切换工作树。第二条复用首次成功拉取的引用，不联网。旧缓存首次使用需在线刷新。若任一来源获取失败，程序非零退出，不将失败视为一致。

按文件比较 scripts/upstream.py 的 SOURCES 基线、本地文件和上游最新版本。忽略文本 CRLF 差异。只在本地变化时标为“本地适配”，只在上游变化时标为“上游变更”，两边均改且结果不同时标为“双方改动，需复核”。后者是文件级提示，具体行能否合并需要复查。已收录技能目录内新增、删除的文件也会对比。没有自动合并或安装新技能。

人工合并并通过自检后再将对应来源的完整提交号写回 SOURCES，同步更新下方记录。不同版本尚未全部核对时保留原基线。

## 本地改造（合并时保留）

- 不自动搜索/安装外部 skill：只报告缺口，用户批准才装（plan、review）。
- 不写死某个工具的专属工具名和模型 ID：写意图 + 降级方式（全部）。
- 不假设对话记录位置/格式；挖出内容只留本地（ruminate）。
- skills 路径用 `.agent/skills/`（反重力 workspace 约定）；verify 生成器输出 `.agents/skills/verify-<app>/`、功能地图 `references/features/`，优先沿用已有验证目录或宿主可发现的根目录。
- verify 双技能保留上游 `disable-model-invocation: true`（手动触发）、功能地图示例和 maintain 完整流程；本地只加凭据只记名、隔离实例、证据分层、修复二测、shell/绝对路径规矩。
- 本地新增：`brain/` 骨架、README、本文件、scripts/，上游更新不碰。
- 通用玩法（2026-12-26）：how/plan/review/brain 文末「本地规矩」节，源自 Google 官方 70 条指南筛选，合并上游时保留。
- poteto 经验四条（2026-12-26）：plan（复述目标、目标大胆）/review（empirical、少互审）/how（先补词汇）文末本地规矩追加，源自 poteto 经验清单，合并上游时保留。

- blast-radius、tdd 保留手动调用。保留中文触发说明、只读分析、单 Agent 顺序检查、隔离数据和按请求区分补测试与修复。
- create-design-md 只读采集，不自动下载 CLI，缺工具时区分草稿与已验证输出。三个目录均保留上游 MIT LICENSE，更新时核对原仓库 ibelick/skills 的 LICENSE 和 cursor/plugins 的 pstack/LICENSE。

## 融入现有技能的参考内容

- cursor/plugins 的 pstack/skills/architect、correct 和 interrogate 分别作为 plan、reflect、review 的方法来源。上游变动时提示人工复核，不创建同名目录。保留只读诊断和无 arena 依赖的方案比较。why 保留上游手动标记与 MIT 声明，适配为中文只读溯源。
- poteto/brainmaxxing 的六条原则以中文摘要写在 brain/principles/，该目录附上游 MIT 许可。scripts/upstream.py 的 PRINCIPLES 登记文件名，逐个对比原文、当前摘要和新版。保留原有 encode-lessons-in-structure。自动对比范围不含用户自行添加的知识条目。

- review 吸收 interrogate 的反证和复验流程。默认单人只读执行，不引入 arena 依赖。可核查的静态结论与实际运行结果分开报告。

## 同步记录

| 日期 | 上游 | 上游提交 | 说明 |
|---|---|---|---|
| 2026-12-25 | poteto/brainmaxxing | ec4d8e4 | 首次登记；brain/reflect 与上游一致，plan/review/ruminate 差异为本地改造 |
| 2026-12-25 | poteto/how | b1ef429 | 首次登记；差异为本地改造 |
| 2026-12-25 | ibelick/skills | 301548b | 首次登记；extract-taste 与上游一致 |
| 2026-12-26 | cursor/plugins | 3f7f415 | verify 双技能入库；上游骨架全保留，差异为本地规矩适配 |
| 2026-12-26 | cursor/plugins | 3f7f415 | 引入 blast-radius、tdd 并适配单 Agent 和本地执行边界 |
| 2026-12-26 | ibelick/skills | 301548b | 引入 create-design-md 并适配离线环境 |
| 2026-12-26 | cursor/plugins | 3f7f415 | why 独立适配，architect 与 correct 作为参考 |
| 2026-12-26 | poteto/brainmaxxing | ec4d8e4 | 新增六条原则摘要和索引检查 |

每次合并上游更新后，在上表加一行（日期、仓库、新提交、合了什么）。

## 通用适配说明

- 保留五个手动标记，计划与评审默认串行，缺少索引钩子时检查计划链接。
- 保留非交互网页采集、快照原子替换、完整本地历史提取和独立输出目录。上游合并后运行 README 中的自检与测试。
