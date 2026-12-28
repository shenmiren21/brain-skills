#!/bin/sh
set -eu
exec "${BRAIN_PYTHON:-python3}" "$(dirname "$0")/../scripts/brain_index.py" rebuild "$@"
