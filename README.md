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
| `why` | 查设计原因：从 commit 与 PR 记录答为什么这么定，引用原话、标推断（手动触发） |
| `create-verification-skill` | 给项目生成专属 verify 技能：功能地图 + 实跑证据（手动触发） |
| `maintain-verification-skill` | 维护 verify 技能与功能地图：对账、实跑、只出已证明的修正（手动触发） |

## 安装模型：技能全局，brain 随项目

- **技能装全局**：`skills/` 下各目录装到全局技能目录
  （或由 magpie 统一供给各工具）。新建任何项目都能调用，
  不用每个项目拷一遍。
- **brain 随项目**：`brain/` 是项目级长期记忆（原则、计划、教训），
  每个项目根目录一份。不要装全局——所有项目共用一份会互相污染。
  新项目没拷 brain 时，plan/reflect/meditate 首次运行会自建骨架
  （目录 + index.md + principles.md），无需手动拷。

之后在对话里说触发词即可，如
「reflect」「meditate」「plan this」「review this」。

## 安全约定

- 不自动搜索/安装外部 skill（供应链风险）；缺领域 skill 时只报告，
  用户明确批准后才安装，并记录装了什么。
- ruminate 挖出的内容可能含敏感信息，只留本地，不外发。

## 说明

- 许可证见 [LICENSE](LICENSE)（MIT，上游同）。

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
| 多智能体 + skills 点名触发 | 全部（why 和 verify 双技能手动触发） |

## 运行与回归测试

- 保持 10 个独立技能和 2 个可选 [Hook](hooks/README.md)。项目根目录用于定位 brain，技能目录从宿主实际加载的 SKILL.md 定位。
- meditate 和 ruminate 使用 Python 3.9+，Windows 可用 `py -3`。快照可直接运行 snapshot.py，原 snapshot.sh 入口需要 sh 和 python3。两个 Hook 与上游同步脚本仍需 POSIX shell（Windows 可用 Git Bash）。
- ruminate 优先指定会话目录。明确需要跨项目查找时才用 auto。日期按本地文件修改时间计算，默认忽略小于 500 字节的文件。每次使用新的空输出目录。
- 在仓库根目录运行 `python3 -B -m unittest discover -s tests -v`。测试只用临时项目、模拟会话与离线上游，不读取真实历史。缺少 sh 时跳过 Shell 用例。
