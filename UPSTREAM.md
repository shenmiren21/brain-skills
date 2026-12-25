# Upstream 同步接口

本仓库的 skills 不是从零写的：`upstream/` 保存上游原样快照，`skills/` 是
本地适配版。保留这条接口的目的：上游出新版时，能三方合并进来，而不是
覆盖掉本地改造，或对着新版重新适配一遍。

## 来源登记

| Skill | 上游来源 | 快照日期 | 本地改造 |
|---|---|---|---|
| brain | 本地 magpie 库（原始出处未登记） | 2026-12-25 | 无 |
| extract-taste | ibelick/skills（MIT） | 2026-12-25 | 无 |
| how | 本地 magpie 库（原始出处未登记） | 2026-12-25 | 工具名去绑定 |
| meditate | 本地 magpie 库（原始出处未登记） | 2026-12-25 | 审批门、工具名去绑定 |
| plan | 本地 magpie 库（原始出处未登记） | 2026-12-25 | 删自动装 skill、工具名去绑定 |
| reflect | 本地 magpie 库（原始出处未登记） | 2026-12-25 | 路径 `.agent/skills/` |
| review | 本地 magpie 库（原始出处未登记） | 2026-12-25 | 删自动装 skill、工具名去绑定 |
| ruminate | 本地 magpie 库（原始出处未登记） | 2026-12-25 | 记录路径去假设、敏感信息约定 |

知道某个 skill 的原始仓库后，把地址和许可证补进上表；补齐后可用
`git remote add upstream-<skill> <url>` + `git subtree pull` 直接拉更新。

## 更新流程

1. 拿到上游新版，先整目录覆盖 `upstream/<skill>/`（保持原样，不做任何本地修改），提交一次，提交信息写清上游版本/日期。
2. 三方合并到适配版：基线 = 旧 upstream，本地 = `skills/<skill>/`，新版 = 新 upstream。
   单文件可用 `git merge-file skills/<skill>/SKILL.md <旧upstream文件> upstream/<skill>/SKILL.md`；
   或直接让 agent 按三方差异合并，冲突处保留本地改造意图（见下）。
3. 合并后跑 `sh scripts/check-upstream.sh` 复查差异清单，确认剩下的差异
   全部是登记在案的本地改造，没有上游新内容被漏掉。
4. 提交合并结果，更新上表的快照日期。

## 本地改造意图（合并冲突时保留这些）

- 不自动搜索/安装外部 skill：只报告缺口，用户批准才装（plan、review）。
- 删除/合并 brain 笔记等不可逆操作先批准（meditate）。
- 不写死某个工具的专属工具名和模型 ID：写意图 + 降级方式（全部）。
- 不假设对话记录位置/格式；挖出内容只留本地（ruminate）。
- skills 路径用 `.agent/skills/`（反重力 workspace 约定）。

## 约定

- `upstream/` 只放上游原样文件，永不在里面做本地修改——它是合并基线，
  改了基线三方合并就失效。
- 本地新增文件（brain/ 骨架、README、本文件、scripts/）不在 upstream 里，
  上游更新不碰它们。
