#!/bin/sh
# 从原作者 GitHub 拉取上游更新，与本地适配版 skills/ 对比。
# 上游代码只进 .upstream-cache/（已 gitignore），不进本仓库。
# 用法：sh scripts/fetch-upstream.sh [--offline]
set -eu
if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--offline" ]; }; then
  echo "Usage: sh scripts/fetch-upstream.sh [--offline]" >&2
  exit 2
fi
cd "$(dirname "$0")/.."
CACHE=.upstream-cache

fetch() { # $1=目录名 $2=仓库URL
  if [ -d "$CACHE/$1/.git" ]; then
    git -C "$CACHE/$1" pull -q --ff-only
  else
    git clone -q --depth 1 "$2" "$CACHE/$1"
  fi
  revision=$(git -C "$CACHE/$1" log -1 --format='%h (%cs)')
  echo "$1 @ $revision"
}

if [ "$#" -eq 0 ]; then
  mkdir -p "$CACHE"
  fetch brainmaxxing https://github.com/poteto/brainmaxxing
  fetch how https://github.com/poteto/how
  fetch cursor-plugins https://github.com/cursor/plugins
fi
echo

compare() { # $1=skill名 $2=上游路径
  if [ ! -f "$2/SKILL.md" ] || [ ! -f "skills/$1/SKILL.md" ]; then
    echo "$1: 缺少本地或上游 SKILL.md，无法对比" >&2
    return 2
  fi
  if report=$(diff -rq "$2" "skills/$1"); then
    echo "$1: 与上游一致"
  else
    status=$?
    [ "$status" -eq 1 ] || return "$status"
    echo "$1: 有差异（diff -u $2/SKILL.md skills/$1/SKILL.md）"
    printf '%s\n' "$report"
  fi
}

for s in brain meditate plan reflect review ruminate; do
  compare "$s" "$CACHE/brainmaxxing/.agents/skills/$s"
done
compare how "$CACHE/how/skills/how"
compare why "$CACHE/cursor-plugins/pstack/skills/why"
compare create-verification-skill "$CACHE/cursor-plugins/pstack/skills/create-verification-skill"
compare maintain-verification-skill "$CACHE/cursor-plugins/pstack/skills/maintain-verification-skill"

echo
echo "合并上游更新时保留 UPSTREAM.md 里登记的本地改造；合并后更新那里的同步记录。"
