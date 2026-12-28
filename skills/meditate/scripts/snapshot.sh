#!/bin/sh
# Compatibility entry point for existing shell callers.
set -eu
exec "${BRAIN_PYTHON:-python3}" "$(dirname "$0")/snapshot.py" "$@"
