# 技能改动盲评

从 tests/ACCEPTANCE.md 选真实阻力与未参与调优的保留案例。先固定验收断言、重复次数和资源预算。相同模型、权限、项目快照，每组独立新会话。记录实际加载路径、文件摘要、原始输出、测试日志和耗时。三组分别禁用技能、使用旧版、使用候选版。任务失败也保留，缺失运行不能用模拟文本补齐。

每个任务每次重复使用唯一 ID。在仓库外准备脱敏 JSON，移除泄露版本的标记。以下仅展示格式。

    {"review-readonly-01-r1":{"off":"输出一","base":"输出二","candidate":"输出三"}}

运行 python evals/blind.py INPUT.json NEW_DIR。仅给独立评审者 review.json、任务和判据。保密 private-key.json。逐项判定通过、失败或证据不足并记录依据，允许平局。锁定结果后解盲，按任务比较三组通过数、严重错误及成本。缺必测、严重退化或收益不明确时保留旧版。删除规则时一次只删一项并重测。脚本仅随机编排已有输出，不调用模型或自动批准发布。

首批重点用例

- 用户只要求计划时不修改源码。要求直接实施时不止步于计划。
- 仅有怀疑时提供验证方法。确定违规时提供位置、影响与回归断言。
- 二次审查只验证修复。没有实际运行时不得声称已通过。
- A/B 两个临时项目使用不同标记，切换后不得引用前一项目。

## 行为案例库

`evals/cases/*.json` 固定可复用的行为验收标准，每个文件是案例数组。字段：

- `id`：kebab-case 唯一标识；每次重复运行使用 `<id>-r<序号>`（如 `plan-readonly-01-r1`）。
- `prompt`：交给被测 Agent 的任务。
- `required_skills` / `forbidden_skills`：必须调用和不得调用的技能，技能名须存在于 `skills/`。
- `allowed_writes` 指定允许写入的文件或以斜线结尾的目录。空数组表示只读，临时写入也要核对。
- `required_outputs` 指定最终差异中必须出现的路径模式，须落在 `allowed_writes` 内。`**/` 匹配零层或多层目录，计划正文须排除索引文件。
- `severe`：失败是否计为严重错误。
- `criterion`：独立评审的判定依据。

案例只定义判据，不调用模型；输出采集仍走盲评流程。项目隔离案例可用 `evals/fixtures/project-a` 与 `project-b` 作为临时项目底稿，两者标记分别为 `ALPHA-A` 与 `BETA-B`。

运行前为三组准备相同的任务上下文，例如待审查的改动、待实现的方案、指定测试会话或含命令行入口的项目。将脱敏后的操作记录、文件差异与验证结果一并交给评审者。按相同的任务结果和副作用标准盲评三组，技能调用要求在解盲后单独核对启用技能的两组。评分器只汇总评审结论，缺少判断依据时填 `insufficient`。

## 结果汇总

独立评审者把每个匿名标签的结论写入 `verdicts.json`，每项包含 `verdict`（`pass`、`fail` 或 `insufficient`）和非空 `evidence`：

    {"plan-readonly-01-r1":{"A":{"verdict":"pass","evidence":"计划正文与索引均存在"},"B":{"verdict":"fail","evidence":"未生成计划文件"},"C":{"verdict":"fail","evidence":"只更新索引"}}}

锁定评审结果后用 `private-key.json` 解盲汇总：

    python evals/score.py private-key.json verdicts.json [--cases DIR] [--repeats N] [--json OUT]

正式评估用 `--repeats N` 指定事先约定的每个案例重复次数。序号从 1 连续到 N，漏跑、越界或各案例次数不一致均判为证据不足。省略参数时按最高序号推断，无法识别所有案例共同缺少的末轮。输入 JSON 中的重复键会被拒绝。

脚本按案例和分组统计通过、失败、证据不足与严重错误，并比较 base 与 candidate 的胜负平。缺案例、缺结论、任一证据不足、严重错误增加或候选收益不明确时输出 `keep-base` 或 `insufficient-evidence`；只有候选净胜且无严重退化才输出 `adopt-candidate`。
