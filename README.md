# Brain Skills

适用于 Antigravity 等编程助手的通用技能库。这里有 **14 个技能入口**，可以单独使用，也可以按任务组合。另有 **7 条工程原则**，供规划、评审和复盘时查阅。

想了解某段代码现在怎么运行，用 `how`。想知道当初为什么这样写，用 `why`。准备改动前想知道哪里可能受影响，用 `blast-radius`。

## 组成

以下示例可以直接发给编程助手。需要指定技能时，在请求前加上技能名。每行的「原文」链接都指向该技能的实际执行说明。

### 理解代码与制定方案

| 技能 | 什么时候用 | 调用示例 |
|---|---|---|
| `how` | [原文](skills/how/SKILL.md) · 从入口追踪调用链，解释数据流和关键分支。 | 从点击保存开始，追到数据写入，标出关键文件。 |
| `why` | [原文](skills/why/SKILL.md) · 只读查找提交、评审和设计记录，区分作者原意、推断与未知。 | 查一下超时为什么设为 30 秒，给出最早的依据。 |
| `plan` | [原文](skills/plan/SKILL.md) · 对比架构、接口和状态归属，拆分实施步骤与验收条件，只交付计划。 | 比较集中缓存和模块独立缓存的代价，列出迁移与回退步骤。 |
| `blast-radius` | [原文](skills/blast-radius/SKILL.md) · 分析改动会波及哪些调用方、数据格式与旧版本，尽量用实测核实关键假设。 | 如果把返回字段从数字改成字符串，哪些调用方会出错？先别改代码。 |

### 审查、修复与验证

| 技能 | 什么时候用 | 调用示例 |
|---|---|---|
| `review` | [原文](skills/review/SKILL.md) · 审查代码、差异或计划，按风险报告证据及测试缺口，默认只读。 | 审查本次改动，优先找可能丢失数据的分支。 |
| `tdd` | [原文](skills/tdd/SKILL.md) · 先用失败测试复现缺陷，明确要求修复时再改实现并重跑。 | 为重复提交生成两条记录的问题补回归测试，复现后修复并重跑。 |
| `create-verification-skill` | [原文](skills/create-verification-skill/SKILL.md) · 首次为可运行的项目生成专属验证技能，记录启动方式、功能地图和验证证据。 | 实跑一个导入流程，生成这个项目的验证技能，标清前置条件。 |
| `maintain-verification-skill` | [原文](skills/maintain-verification-skill/SKILL.md) · 核对已有验证技能和实际行为，只修正有证据的验证文档或脚本。 | 核对改版后的功能地图，实跑已有路径，产品缺陷单独报告。 |

### 视觉参考与设计规范

| 技能 | 什么时候用 | 调用示例 |
|---|---|---|
| `extract-taste` | [原文](skills/extract-taste/SKILL.md) · 从图片、网页或视频提取配色、字体、间距和关键元素，制作可查看的风格画布。 | 提取这张截图的视觉风格，标出哪些数值只能估算。 |
| `create-design-md` | [原文](skills/create-design-md/SKILL.md) · 根据现有产品源码或公开页面生成或更新 DESIGN.md，保留有证据支持的规范。 | 从当前主题和组件整理设计规范，列出冲突项，不改产品源码。 |

### 项目知识与复盘

| 技能 | 什么时候用 | 调用示例 |
|---|---|---|
| `brain` | [原文](skills/brain/SKILL.md) · 直接查阅或维护知识笔记，以及索引和笔记之间的链接。 | 把已确认的重试策略补进现有笔记，并检查索引能否找到它。 |
| `reflect` | [原文](skills/reflect/SKILL.md) · 复盘本次会话，或只读诊断反复出现的错误，按独立事件计数。 | 这次纠正的问题以前出现过吗？列证据和预防办法，只诊断。 |
| `ruminate` | [原文](skills/ruminate/SKILL.md) · 从指定的本地历史对话中提取跨会话规律，去重后列出候选，获准后才写入。 | 只看我指定的本地记录，找出多次强调但尚未记录的约定。 |
| `meditate` | [原文](skills/meditate/SKILL.md) · 审计已有知识库，找过时、重复或互相矛盾的笔记，先给出调整清单。 | 检查已有笔记中哪些结论过期了，列出依据，先不删除。 |

本次只新增了一个独立入口，即 `why`。`plan` 吸收了上游 `architect` 的方案比较方法，`reflect` 吸收了 `correct` 的只读诊断方法。两者都无需另装。

## 工程原则

[原则索引](brain/principles.md) 收录以下七条。它们是项目可选的参考文档，不占技能入口，也不会自动执行检查。

### 本次新增的六条

| 原则 | 实际工作中怎么用 |
|---|---|
| [修复根因](brain/principles/fix-root-causes.md) | 从可复现的失败出发，定位最早违反约定的环节，用同一案例验证修复前后的差异。 |
| [验证真实结果](brain/principles/prove-it-works.md) | 按用户能观察到的结果验收。例如导出后重新打开文件核对数据，不能只看编译通过。 |
| [保证操作幂等](brain/principles/make-operations-idempotent.md) | 检查重复提交、失败重试和中断恢复，确认不会产生重复记录或额外副作用。 |
| [明确模块边界](brain/principles/boundary-discipline.md) | 说明谁负责输入校验、状态写入和错误处理，避免多处重复解释同一份数据。 |
| [增加之前先做减法](brain/principles/subtract-before-you-add.md) | 新增接口或依赖前先检查已有实现能否复用，确认兼容性后再考虑清理旧路径。 |
| [控制上下文用量](brain/principles/guard-the-context-window.md) | 先查索引，再按需读取相关片段。保留证据位置、未决问题和下一步。 |

### 原有的一条

[将经验落实为可执行约束](brain/principles/encode-lessons-in-structure.md) · 如果一种错误能用类型、静态检查、测试或脚本拦住，就把检查放进日常流程，减少对人工记忆的依赖。

## 安装与调用

1. 从 `skills/` 复制需要的完整技能目录，保留脚本、模板和许可证。Antigravity 项目级目录优先用 `.agents/skills/`，已经使用 `.agent/skills/` 的项目可继续沿用。避免重复安装。
2. 需要项目知识库时，将 `brain/` 合并到项目根目录。已有知识库只补缺失文件和索引链接，保留原有记录。
3. 在助手中检查技能是否加载。支持斜杠命令时可尝试 `/why`，也可在对话中明确点名。仓库更新不会自动同步到已复制的项目目录。

`why`、`blast-radius`、`tdd` 和两个验证技能保留了上游手动调用标记。不同宿主对标记的支持可能不同，涉及写入时应在请求中说明允许改动的范围。

## 安全约定

- 不自动搜索/安装外部 skill（供应链风险）；缺领域 skill 时只报告，
  用户明确批准后才安装，并记录装了什么。
- ruminate 挖出的内容可能含敏感信息，只留本地，不外发。

## 说明

- `extract-taste/canvas/annotate.js` 为 @neueface/annotate（MIT）。
- 部分技能和工程原则目录附带各自的 LICENSE，复制和分发时保留相应许可声明。

上游更新见 [UPSTREAM.md](UPSTREAM.md)：运行 `sh scripts/fetch-upstream.sh` 从原作者仓库拉取对比，拉取的缓存不提交到本仓库。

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

历史提取使用新的空目录，保留符合提取条件的用户和助手文本，输出仅限本地。快照目录为空、读取失败或历史提取失败时停止使用结果。旧版安装请同步替换整个技能目录内的相关文件，尤其是 snapshot.sh 与 snapshot.py。
