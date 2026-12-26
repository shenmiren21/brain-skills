# Brain Skills

一套以 `brain/` 知识库为核心的 agent 工作流 skills，适配反重力（Antigravity）等支持
Agent Skills 的工具，不写死模型、不写死某个工具的专属工具名。

## 组成

| Skill | 用途 |
|---|---|
| `brain` | 知识库地基：`brain/` 目录结构、索引、wikilink、写入门槛 |
| `reflect` | 复盘当前会话，按证据只读诊断重复错误 |
| `meditate` | 定期审计整个 brain：剪过期、合并重复、提炼原则 |
| `ruminate` | 挖历史对话记录，找没沉淀的模式（先确认记录位置与格式） |
| `plan` | 比较架构、接口和状态归属，分阶段制定计划，不实施 |
| `review` | 基于 `brain/principles.md` 的原则对照评审，默认只评审不改代码 |
| `how` | 解释代码库架构；复杂问题派探索子 agent，可选多视角 critic 评审 |
| `why` | 只读追溯历史决策，引用提交和评审记录，标明推断与缺口 |
| `extract-taste` | 把视觉参考（网站/图片/视频/app）提炼成可构建的 taste canvas |
| `create-verification-skill` | 给项目生成专属 verify 技能：功能地图 + 实跑证据（手动触发） |
| `maintain-verification-skill` | 维护 verify 技能与功能地图：对账、实跑、只出已证明的修正（手动触发） |
| `blast-radius` | 手动分析拟议变更或 diff 的影响范围，默认只读 |
| `tdd` | 手动复现 Bug，按授权补测试或修复并验证 |
| `create-design-md` | 从已有项目或公开页面整理 DESIGN.md |

## 安装（反重力 Antigravity）

把 `skills/` 下各目录拷到项目的 `.agent/skills/`（workspace 级），
需要知识库时，将 `brain/` 骨架合并到项目根目录，只补缺失文件，不覆盖现有记录。之后在对话里说触发词即可，如
「reflect」「meditate」「plan this」「review this」。

## 安全约定

- 不自动搜索/安装外部 skill（供应链风险）；缺领域 skill 时只报告，
  用户明确批准后才安装，并记录装了什么。
- ruminate 挖出的内容可能含敏感信息，只留本地，不外发。

## 说明

- `extract-taste/canvas/annotate.js` 为 @neueface/annotate（MIT）。
- 本仓库未附许可证文件，默认保留所有权利；要开源请自行添加 LICENSE。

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
| 多智能体 + skills 点名触发 | 复杂任务按需并行。两个验证技能、blast-radius、why 和 tdd 带手动标记，实际行为取决于宿主 |

## 选择技能

- “这个超时值现在如何生效？”用 `how` 追代码。“当初为什么定为这个值？”点名 `why` 查提交与评审。没有历史证据时保留未知。
- “比较两个模块拆分方案，先不写代码。”用 `plan` 比较接口、状态归属、迁移风险与验证成本。
- “这个错误为什么总出现？只诊断。”用 `reflect` 按独立事件计数并提出可验证的防范措施，不改文件。

14 个独立入口以 skills 目录为准。architect 和 correct 的方法分别纳入 plan 和 reflect，无须额外安装。工程原则是当前项目可选的参考资料，见 [原则索引](brain/principles.md)。已有知识库只补缺失的原则和链接，保留项目自己的内容与许可证。

## 三个独立技能的使用示例

以下示例使用 blast-radius、tdd 和 create-design-md。

已有安装只需将 skills 下的三个同名目录（含 LICENSE）复制到项目的 `.agent/skills/`。其他宿主使用其项目技能目录，避免重复安装。无需 brain、pstack 主入口或多模型。支持手动调用的宿主可用以下示例，否则在对话中点名相应技能。

- `/blast-radius` 检查这次接口字段改名会影响哪些导入、查询和旧数据读取路径，只报告证据。
- `/tdd` 给“缺失目录仍返回成功”补回归测试，先复现，再修复并重跑。
- `/create-design-md` 根据当前项目的组件和主题生成 DESIGN.md，列出来源与未验证项。

影响分析和 TDD 保留上游手动触发标记，具体支持取决于宿主。设计规范验证只使用已安装工具。GitHub 仓库更新不会自动改变已复制到其他项目的文件。

## 使用边界与降级

技能库独立于业务项目。只读取当前任务明确指定的项目和记录。默认单 Agent 执行，按需加载引用材料。安装以宿主可发现的项目目录为准，不同时向多个目录复制。

| 场景 | 优先选择 | 缺少条件时 |
|---|---|---|
| 了解现状、制定计划、审查变更 | how、plan、review 各管一个阶段 | 缺少知识库时用源码和文档，计划在回复交付 |
| 维护记录 | brain 直接编辑，reflect 复盘本次，ruminate 回顾历史，meditate 整理已有笔记 | 无可用知识库时仅列候选或报告阻塞，不自动建库 |
| 视觉参考与设计规范 | extract-taste 生成画布，create-design-md 生成规范 | 前者实测需要 Node 18+ 和 Chromium，后者 CLI 缺失时注明草稿 |
| 生成或维护验证流程 | create-verification-skill 首建，maintain-verification-skill 维护 | 无可运行实例时列出未验证项，不声称通过 |

## 本地自检

从仓库根目录运行，使用 Python 3.10+，Windows 可将 python 换成 py -3。脚本无第三方 Python 依赖。

```sh
python -X utf8 scripts/check_skills.py
python -X utf8 -m unittest discover -s tests -v
```

自检按本仓库约定检查目录、单行元数据、手动标记、README 登记、关键脚本、模板和引用。新增技能时一并更新 scripts/upstream.py 的映射与检查清单。测试只用临时合成数据，缺少 Git 或 Node 时对应测试会显示跳过。自检无法证明宿主实际触发成功。

历史提取使用新的空目录，保留完整对话文本，输出仅限本地。快照目录为空、读取失败或历史提取失败时停止使用结果。旧版安装请同步替换整个技能目录内的相关文件，尤其是 snapshot.sh 与 snapshot.py。
