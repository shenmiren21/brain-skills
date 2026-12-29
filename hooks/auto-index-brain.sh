#!/bin/sh
set -eu
script="$(dirname "$0")/../scripts/brain_index.py"
set -- "$script" rebuild "$@"
if [ -n "${BRAIN_PYTHON:-}" ]; then
    exec "$BRAIN_PYTHON" "$@"
fi
if [ "${OS:-}" = Windows_NT ]; then
    if command -v py >/dev/null 2>&1; then exec py -3 "$@"; fi
    exec python "$@"
fi
exec python3 "$@"
