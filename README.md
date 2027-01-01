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
| `optimize` | 分析工程成本和瓶颈，独立证伪、配对测量、收益与风险分级（手动触发） |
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

## 工程优化

当前为手动试用版。可按[十项检查表](skills/optimize/references/audits.md)选择方向。配对脚本会同时报告中位收益、退化次数和最差样本。优化变更走独立草稿 PR，禁止直推默认分支。

点名 `/optimize 只分析当前项目的测试和构建耗时`。默认只读。可选用最近六个月的本地记录，缺失时报告实际范围。技能不自动收集历史、设置保留期或发布 PR。独立证伪需要委派授权，否则标为自检。指标格式、审批边界和回访步骤见 [optimize](skills/optimize/SKILL.md)。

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
| 多智能体 + skills 点名触发 | 全部（optimize、why 和 verify 双技能手动触发） |

## 运行与回归测试

保持 11 个独立技能和 2 个可选 [Hook](hooks/README.md)。通用技能从宿主加载位置解析脚本。
Antigravity 启动注入和笔记写入后重建需按 [Hook 配置](hooks/README.md)启用 `--antigravity`。启用前备份手写根索引。普通改动按需取用技能。历史决策用 why，生成和维护项目验证技能也须手动点名。
重要缺陷遵循[检查前移](brain/principles/encode-lessons-in-structure.md)，验收时区分实测、模拟和未验证。
项目事实留在自己的 brain，通用改进先在分支验证，替换全局安装需明确授权。

- 脚本使用 Python 3.9+，建议 3.12。macOS 和 Linux 使用 python3，Windows 可用 py -3。
- meditate 直接使用 snapshot.py，ruminate 必须显式指定会话来源和输出目录，明确跨项目需求才使用 auto。
  日期按本地修改时间计算，默认保留短会话与短纠正。使用来源目录外的新空目录，每文件解压后默认上限 64 MiB。
  本地 `sources.json` 记录来源、摘要和过滤统计。按候选项目分批，未知来源单列。路径与已遮盖常见凭据的文本都必须留在本地，无法确认模型处理位置时停止。
  快照和会话脚本请直接指定真实来源目录，扫描时跳过符号链接、Windows 联接和嵌套 Git 项目。处理 `.jsonl.zstd` 文件需另装 `zstd` 或 Python `zstandard`。
- Shell 入口和上游同步需要 sh，Windows 可用 Git Bash。原生 PowerShell 可直接使用 Python 运行两个 Hook。
- 测试需要 PyYAML 和 zstandard。下列命令在仓库根目录执行，建议使用独立虚拟环境。

```sh
# macOS / Linux
python3 -m pip install PyYAML==6.0.2 zstandard==0.23.0
python3 -B -m unittest discover -s tests -v
```

```powershell
# Windows
py -3 -m pip install PyYAML==6.0.2 zstandard==0.23.0
py -3 -B -m unittest discover -s tests -v
```

测试使用临时项目、模拟会话、模拟宿主事件与离线上游。没有 sh 时跳过 Shell 用例。
CI 目标为 Linux、macOS 和 Windows 上的 Python 3.12，另在 Ubuntu 上检查最低版本 3.9，实际状态以 Actions 记录为准。
[宿主与项目验收](tests/ACCEPTANCE.md)单独记录实际行为，静态测试无法证明 Agent 会正确调用技能。

## 协调与验证

本仓库的 AGENTS.md 由主 Agent 执行。其他项目可按需将[协调约定](AGENTS.md)合并进宿主实际读取的项目指令，保留已有约束。单独安装技能无需此文件。它不启动后台进程，也不自动写入 main。

安装上面的测试依赖后，使用 `python -B scripts/verify.py` 严格验收（需 sh）。macOS 可用 `python3`。Windows PowerShell 可按如下方式仅为当前窗口添加 Git Bash，并让 Shell 脚本使用已安装测试依赖的同一个 Python。请根据本机 Git 位置调整。

```powershell
$env:Path = "C:\Program Files\Git\bin;$env:Path"
$env:BRAIN_PYTHON = py -3 -c "import sys; print(sys.executable)"
py -3 -B scripts/verify.py
```

新增、重命名或删除测试时同步维护 [必测清单](tests/required.txt)。严格入口核对发现和成功执行的用例 ID，遇到缺项、重复、未登记、跳过或失败时返回非零，并逐行报告离线回归、必测清单、各平台宿主证据和技能效果的覆盖状态；未传宿主报告时对应项标为未验证。完整宿主验收可用 `--require-platform` 指定必须提交的平台，用 `--summary-json` 输出机器可读状态。未安装 sh 的本地开发可使用上面的 unittest 命令查看部分结果。
技能行为对照见 [盲评说明](evals/README.md)，其中包含固定行为案例库与 `score.py` 汇总。回归测试通过仅代表工程检查通过。
