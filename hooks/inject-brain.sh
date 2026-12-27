#!/bin/sh
# 通用版：输出 brain 索引，供任何支持启动 hook 的工具注入上下文。
# 用法：sh hooks/inject-brain.sh [brain目录，默认 ./brain]
BRAIN="${1:-brain}"
[ -f "$BRAIN/index.md" ] || exit 0
cat "$BRAIN/index.md"
