#!/bin/sh
# 通用版：重建 brain/index.md（列出 brain 下所有 md 及首行标题）。
# 用法：sh hooks/auto-index-brain.sh [brain目录，默认 ./brain]
BRAIN="${1:-brain}"
[ -d "$BRAIN" ] || exit 0
OUT="$BRAIN/index.md"
{
  echo "# Brain Index"
  echo
  find "$BRAIN" -name "*.md" ! -name "index.md" | sort | while read -r f; do
    title=$(grep -m1 "^# " "$f" | sed 's/^# //')
    echo "- ${f#$BRAIN/}${title:+ — $title}"
  done
} > "$OUT.tmp" && mv "$OUT.tmp" "$OUT"
