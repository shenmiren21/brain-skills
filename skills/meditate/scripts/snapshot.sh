#!/bin/sh
set -eu
script="$(dirname "$0")/snapshot.py"
if command -v python3 >/dev/null 2>&1; then exec python3 "$script" "$@"; fi
exec python "$script" "$@"
