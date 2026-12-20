#!/usr/bin/env bash
# The whole restore, from the stop time to the closing lines: see restore.py.
exec python3 -I "$(dirname "${BASH_SOURCE[0]}")/restore.py" "$@"
