#!/bin/sh
# 列出 upstream/（上游原样）与 skills/（本地适配版）的差异。
# 正常状态：差异应全部对应 UPSTREAM.md 登记的本地改造。
# 上游更新合并后跑一次，确认没有上游新内容被漏掉。
set -eu
cd "$(dirname "$0")/.."
diff -rq upstream skills || true
echo
echo "逐文件差异：sh scripts/check-upstream.sh 后用 diff -u upstream/<skill>/SKILL.md skills/<skill>/SKILL.md 查看"
