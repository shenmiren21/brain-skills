#!/bin/sh
# 从原作者 GitHub 拉取上游更新，与本地适配版 skills/ 对比。
# 上游代码只进 .upstream-cache/（已 gitignore），不进本仓库。
# 用法：sh scripts/fetch-upstream.sh
set -eu
cd "$(dirname "$0")/.."
CACHE=.upstream-cache
mkdir -p "$CACHE"

fetch() { # $1=目录名 $2=仓库URL
  if [ -d "$CACHE/$1/.git" ]; then
    git -C "$CACHE/$1" pull -q --ff-only
  else
    git clone -q --depth 1 "$2" "$CACHE/$1"
  fi
  echo "$1 @ $(git -C "$CACHE/$1" rev-parse --short HEAD) ($(git -C "$CACHE/$1" log -1 --format=%cs))"
}

fetch brainmaxxing https://github.com/poteto/brainmaxxing
fetch how https://github.com/poteto/how
fetch ibelick-skills https://github.com/ibelick/skills
fetch cursor-plugins https://github.com/cursor/plugins
echo

compare() { # $1=skill名 $2=上游路径
  if diff -rq "$2" "skills/$1" >/dev/null 2>&1; then
    echo "$1: 与上游一致"
  else
    echo "$1: 有差异（本地改造和/或上游更新，逐文件看：diff -u $2/SKILL.md skills/$1/SKILL.md）"
    diff -rq "$2" "skills/$1" | sed 's/^/    /' || true
  fi
}

for s in brain meditate plan reflect review ruminate; do
  compare "$s" "$CACHE/brainmaxxing/.agents/skills/$s"
done
compare how "$CACHE/how/skills/how"
compare extract-taste "$CACHE/ibelick-skills/skills/extract-taste"
compare create-verification-skill "$CACHE/cursor-plugins/pstack/skills/create-verification-skill"
compare maintain-verification-skill "$CACHE/cursor-plugins/pstack/skills/maintain-verification-skill"

echo
echo "合并上游更新时保留 UPSTREAM.md 里登记的本地改造；合并后更新那里的同步记录。"
