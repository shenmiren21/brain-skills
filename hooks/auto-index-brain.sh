#!/bin/sh
# Rebuild only the root index. Preserve nested index entries.
set -eu
brain=${1:-brain}
[ -d "$brain" ] || exit 0
cd "$brain"
tmp=$(mktemp -d .brain-index.XXXXXXXX)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
find . -type f -name '*.md' ! -path './index.md' > "$tmp/files"
LC_ALL=C sort "$tmp/files" > "$tmp/sorted"
{
  printf '# Brain Index\n\n'
  while IFS= read -r file; do
    title=$(sed -n '/^# /{s/^# //;p;q;}' "$file")
    printf '%s%s%s\n' "- " "${file#./}" "${title:+ — $title}"
  done < "$tmp/sorted"
} > "$tmp/index"
mv "$tmp/index" index.md
