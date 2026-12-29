#!/bin/sh
# Compatibility entry point for existing shell callers.
set -eu
script="$(dirname "$0")/snapshot.py"
if [ -n "${BRAIN_PYTHON:-}" ]; then
    exec "$BRAIN_PYTHON" "$script" "$@"
fi
if [ "${OS:-}" = Windows_NT ]; then
    if command -v py >/dev/null 2>&1; then exec py -3 "$script" "$@"; fi
    exec python "$script" "$@"
fi
if command -v python3 >/dev/null 2>&1; then
    exec python3 "$script" "$@"
fi
exec python "$script" "$@"
