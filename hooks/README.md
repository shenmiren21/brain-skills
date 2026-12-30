# 两个可选 Hook

技能装全局，索引跟随项目。保留仓库内 hooks/ 与 scripts/ 的相对位置。
将示例的仓库和项目目录替换为实际绝对路径。宿主支持事件时自行配置启动和笔记变更事件。
没有事件接口时，可在项目说明中要求 Agent 在启动时读取索引，更新笔记后重建索引。

## Antigravity 事件配置

在需要自动维护索引的可信项目中合并以下两个配置项到 `.agents/hooks.json`。启用前备份手写的 `brain/index.md`，首次运行下方手动命令重建为生成文件。Windows 的命令由 `cmd /c` 执行。替换示例中的安装路径，保留引号。Linux 和 macOS 将 `py -3` 换为 `python3`，将脚本路径换为绝对路径。

```json
{
  "inject-brain": {
    "SessionStart": [{"command": "py -3 \"D:/brain skills/scripts/brain_index.py\" inject --antigravity"}]
  },
  "auto-index-brain": {
    "PostToolUse": [{
      "matcher": "write_file|edit_file",
      "hooks": [{"command": "py -3 \"D:/brain skills/scripts/brain_index.py\" rebuild --antigravity"}]
    }]
  }
}
```

`--antigravity` 从标准输入读取 UTF-8 JSON。将单个项目根作为工作区打开。仅有一个工作区且事件未给出 `cwd` 时使用此工作区，多工作区时按事件 `cwd` 选择最近的工作区。遇到未注册的嵌套 Git 项目或无法确定归属时返回 `{}`。不会使用 Hook 进程的配置目录作为项目。启动事件通过 `injectSteps` 返回索引，内容来自项目文件，只在信任其内容时启用。

`PostToolUse` 仅处理成功的 `write_file` 和 `edit_file`，要求 `toolCall.args.Path` 是当前项目 `brain/` 下 Markdown 笔记的绝对路径，排除根索引。外部编辑器、Shell、删除、改名以及使用其他工具名的宿主请手动执行 `rebuild`。不携带 `--antigravity` 时下列命令直接操作指定目录，`inject` 输出纯文本。

## macOS / Linux

```sh
LIB="$HOME/Code/brain-skills"
PROJECT="$HOME/Code/HER"
sh "$LIB/hooks/inject-brain.sh" "$PROJECT/brain"
sh "$LIB/hooks/auto-index-brain.sh" "$PROJECT/brain"
```

Shell 在 macOS/Linux 默认调用 python3，Git Bash 优先调用 py -3，无启动器时调用 python。可将 BRAIN_PYTHON 设置为 Python 解释器的绝对路径。

## Windows PowerShell

```powershell
$Lib = "D:\brain-skills"
$Project = "D:\HER"
py -3 "$Lib\scripts\brain_index.py" inject "$Project\brain"
py -3 "$Lib\scripts\brain_index.py" rebuild "$Project\brain"
```

两个入口共用 Python 实现，PowerShell 无需 Git Bash。若没有 py，请使用已安装的 Python 3 解释器。
启动只执行 inject。笔记新增、改名、删除或标题变化时执行 rebuild，排除根 index.md 本身以免循环。
根 index.md 是生成文件，重建会拒绝非空且不符合生成格式的内容。与生成格式完全相同的手写条目无法区分，启用前请备份。相同临时目录下的重建进程通过系统文件锁串行扫描和发布。请把手写内容保存在独立笔记或子目录索引中。
已有手写根索引先备份或提交，再启用重建。首次安装请确认指向当前项目，避免跨项目读取。
默认最多注入 2400 字符，优先主题索引，完整内容留在磁盘。可给 inject 追加
`--max-chars 1000` 调整，或 `--max-chars 0` 读取全部。没有 brain 时两个入口都不写文件。
