#!/bin/sh
# Compatibility entry point for existing shell callers.
set -eu
exec python3 "$(dirname "$0")/snapshot.py" "$@"
