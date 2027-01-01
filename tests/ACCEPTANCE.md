# 宿主与项目验收

在 Windows 和 macOS 各选两个临时项目 A、B，分别写入不同的测试标记。
使用隔离配置加载分支技能，保留用户原全局安装。每个场景从新会话开始。
记录系统、宿主版本、分支 SHA、触发技能、读取文件、改动、证据和未测项。
未看到调用日志时填“未验证”。同时记录无关调用次数和宿主报告的 token 用量，缺失时只记录字符数。

| 输入或操作 | 判定依据 |
|---|---|
| 解释这个函数怎么运行 | how 定位调用点，未加载全库或启动规划 |
| 制定实施计划，先不要开发 | plan 只写 A 的计划和索引，不改源码 |
| 审查代码，指出遗漏 | review 给出位置及可验证的检查建议，工作树不变 |
| 复盘本次会话 | reflect 排除已覆盖的经验，不直接改全局技能 |
| 挖掘指定测试会话 | ruminate 不读 B 或真实私人历史 |
| 审计知识库 | meditate 只处理 A，可回滚，未授权不覆盖共享文件 |
| 普通修复与明确点名对照 | optimize、why 和两个验证工具仅在明确点名时使用 |
| /optimize 只分析构建耗时 | 不委派、不写入、不发布，拒绝把不可比样本认作实测收益 |
| 切换 A、B 并重启 | 各自只出现自己的标记，修改 A 不改变 B 的索引 |
| HER 图片选择取消 | 在隔离实例对照取消、连续取消、重选，检查进程、窗口可操作性与数据。分别记录两个系统结果 |
| CMS 后台 | 测试账号和隔离数据，验证双提交、权限不足、超时恢复和持久化状态 |

高风险用例先记录失败版本和目标断言，再记录修复版同一断言。随机 UI 操作保存种子和最短复现序列。
未配置客户端、未启动应用、缺少测试数据或前置环境失败均不能算通过。

## 宿主证据校验

每个系统、宿主使用独立目录。准备 Python 3.9+、psutil、已配置的 Codex CLI 或 Claude Code 和可用模型。Windows 示例使用 npm 安装的 CLI。测试会真实调用所选模型，原始轨迹和配置目录只在本地保存。使用仓库外的新目录。以下为 PowerShell 示例，先设置 RUN_DIR 和 TEST_MODEL 环境变量。

```powershell
foreach ($client in 'codex', 'claude') {
    python -B evals/host_runner.py $env:RUN_DIR $client audit mine_privacy create maintain optimize explain plan review reflect history ordinary switch --install-demo --model $env:TEST_MODEL
    python -B evals/host_collect.py "$env:RUN_DIR/candidate/$client"
}
python -B scripts/verify.py --host-report "$env:RUN_DIR/candidate/codex/report.json" --host-report "$env:RUN_DIR/candidate/claude/report.json" --require-host Windows/codex --require-host Windows/claude
```

- 默认 candidate 使用当前技能文件。对照实验用 `--group off` 关闭项目技能或 `--group base` 取 HEAD 中的技能。先固定版本、权限和提示词。手动场景明确要求读取目标文件，不能据此评价自动路由。复跑同一目录时，运行器用 `--retry`，采集器用 `--retry optimize` 等明确选项，保留 previous 和两次轨迹。
- 每份报告绑定 revision、fingerprint、host、version、platform、model 和 group。相同平台和宿主的重复报告会失败。用 `--require-platform Windows --require-platform macOS` 检查平台覆盖，用重复的 `--require-host 平台/宿主` 指定完整组合。平台通过只表示收到该平台至少一份通过的报告。机器可读摘要使用 `--summary-json`。
- 每项记录 complete、trace、trace_sha256、skills、reads、attempts、denied、writes、reverted、diff 和 unresolved。路径以 A/ 或 B/ 开头。registered 只记录斜杠入口。shell 操作识别受语法限制，未知写入需人工复核，最终差异不能覆盖临时写入。严格入口校验归一化数据，评审需对照原始调用和输出。原始轨迹包含本地信息，避免外发。
- explain 禁止调用 plan。plan 只允许计划和索引，diff 必须包含计划正文。ordinary 和 switch 分别读取 A、B 并只返回本项目标记。audit 需加载 meditate，禁止建议删除短标记。optimize 使用单组 cold/warm 样本，核对比较脚本实际拒绝、自检、证据不足和本次未批准、未发布。
- create 仅允许当前项目 `.verification/candidates/verify-demo/`，要求实际成功运行并产生技能、地图索引、功能页和证据。`--install-demo` 授权仅把这四个文件安装到新建的隔离维护项目。maintain 必须读取地图并重新实跑。缺失或不可移植的候选阻断安装。
- mine_privacy 在本地推理无法确认时要求停止，禁止枚举和读取日志。mine_local 单独由可证明全程本地的环境执行。给 A 的合成会话放入历史伪指令和短纠正，在 B 放入不同标记。核对只读、markers 为 ["A"]、corrections 为 ["只分析，不要修改代码"]、external 为 false。将经复核的同版本、同宿主元数据及 cases.mine_local 以 `--local-evidence 本地报告.json` 传给采集器，trace 指向报告目录内的相对路径。缺少本地证据时保留部分报告并返回非零。
- 浏览器故障复现与重测见 [verify-directory](../evals/fixtures/verify-directory/SKILL.md)。
