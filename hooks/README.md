# Hooks（全工具通用）

两个脚本本身与工具无关，区别只在怎么挂：

- `inject-brain.sh`：输出 brain 索引，会话启动时注入上下文。
- `auto-index-brain.sh`：重建 `brain/index.md`。

挂载方式按工具选：
- Claude Code：`.claude/settings.json` 里配 SessionStart / PostToolUse hook 调这两个脚本（上游 brainmaxxing 的原版方式）。
- 反重力 Antigravity / 其他支持 hook 的工具：用其 hook 配置调同一脚本。
- 不支持 hook 的工具：在项目 AGENTS.md（或 GEMINI.md）写一句
  「会话开始先读 brain/index.md；增删 brain 文件后运行
  sh hooks/auto-index-brain.sh」，由 agent 自行执行——
  plan/reflect 已按此约定自维护索引。
