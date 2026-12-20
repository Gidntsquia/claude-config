#!/usr/bin/env bash
# What became of every pane apply.sh filled: see verify_report.py.
exec python3 -I "$(dirname "${BASH_SOURCE[0]}")/verify_report.py" "$@"
