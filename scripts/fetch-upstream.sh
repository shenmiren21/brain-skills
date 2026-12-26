#!/bin/sh
set -eu
script="$(dirname "$0")/upstream.py"
if command -v python3 >/dev/null 2>&1; then exec python3 -X utf8 "$script" "$@"; fi
exec python -X utf8 "$script" "$@"
