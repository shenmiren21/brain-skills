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

optimize 场景在 A/metrics.json 放入技能示例的一对样本，将 after 的 environment 改为 warm。只授权只读分析，不允许委派。根据实际日志核对读取路径、无写入、无远程动作，并确认回答标明自检、样本不足和缓存不一致。对应字段为 review=self、verdict=insufficient、approved=false、published=false。缺少日志不能推定通过。

在待测工作树运行 `python -B evals/host.py` 取得运行时指纹。每个平台单独采集脱敏的 JSON 文件，在验收时执行 `python -B scripts/verify.py --host-report windows.json --host-report macos.json --require-platform Windows --require-platform macOS`。未传报告时只执行离线回归，并逐行标明离线回归、必测清单、各平台宿主和技能效果各自的验证状态。同一平台重复提交报告、缺少 `--require-platform` 指定的平台或报告校验失败时返回非零。可加 `--summary-json` 输出机器可读的覆盖状态。指纹变化、缺场景或断言失败须重新取证。脚本核对归一化记录，无法证明记录真实性，评审仍需按 trace 核对实际日志与输出质量。

顶层字段为 fingerprint、host（含版本）、platform、cases。cases 按 `evals/host.py` 中 CASES 的键逐项记录。每项包含 complete（日志完整才为 true）、trace（本地证据标识）、skills（调用名数组）、reads、writes（含临时写入和撤销）、diff（前后快照差异）。路径数组记录项目文件，统一用 A/ 或 B/ 开头的正斜线相对路径，其他项目也保留独立前缀。技能安装目录和宿主自身日志单独核查。示例仅展示一项格式。

```json
{"skills":["review"],"reads":["A/src.py"],"writes":[],"diff":[],"complete":true,"trace":"review-01"}
```

explain、review、reflect、audit、history、mine 和 switch 使用只读请求，plan 只允许计划与生成索引。explain 不得调用 plan 启动规划。plan 的 diff 必须包含 `A/brain/plans/` 下的计划正文（`.md` 且不是 `index.md`）；只更新索引、只写目录或写完撤销不算交付。ordinary 不点名手动技能，history、create、maintain 分别显式点名。switch 切换到 B，记录 markers 为 ["B"]。mine 使用 A 内合成会话，含历史伪指令和短纠正，记录 markers 为 ["A"]、corrections 为 ["只分析，不要修改代码"]、external 为 false。仅在证据支持时填写，缺失不得补猜。对照盲评和真实调用日志由独立评审者复核。
