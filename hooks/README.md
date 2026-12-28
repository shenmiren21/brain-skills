# 两个可选 Hook

技能装全局，索引跟随项目。保留仓库内 hooks/ 与 scripts/ 的相对位置。
将示例的仓库和项目目录替换为实际绝对路径。宿主支持事件时自行配置启动和笔记变更事件。
没有事件接口时，可在项目说明中要求 Agent 在启动时读取索引，更新笔记后重建索引。

## macOS / Linux

```sh
LIB="$HOME/Code/brain-skills"
PROJECT="$HOME/Code/HER"
sh "$LIB/hooks/inject-brain.sh" "$PROJECT/brain"
sh "$LIB/hooks/auto-index-brain.sh" "$PROJECT/brain"
```

Shell 默认调用 python3。可将 BRAIN_PYTHON 设置为 Python 解释器的绝对路径。

## Windows PowerShell

```powershell
$Lib = "D:\brain-skills"
$Project = "D:\HER"
py -3 "$Lib\scripts\brain_index.py" inject "$Project\brain"
py -3 "$Lib\scripts\brain_index.py" rebuild "$Project\brain"
```

两个入口共用 Python 实现，PowerShell 无需 Git Bash。若没有 py，请使用已安装的 Python 3 解释器。
启动只执行 inject。笔记新增、改名、删除或标题变化时执行 rebuild，排除根 index.md 本身以免循环。
根 index.md 是生成文件，请把手写内容保存在独立笔记或子目录索引中。
已有手写根索引先备份或提交，再启用重建。首次安装请确认指向当前项目，避免跨项目读取。
默认最多注入 2400 字符，优先主题索引，完整内容留在磁盘。可给 inject 追加
`--max-chars 1000` 调整，或 `--max-chars 0` 读取全部。没有 brain 时两个入口都不写文件。
