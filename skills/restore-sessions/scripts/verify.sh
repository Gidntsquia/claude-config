#!/usr/bin/env bash
# Waits for the sessions apply.sh reopened and prints the closing lines: see verify_report.py.
exec python3 -I "$(dirname "${BASH_SOURCE[0]}")/verify_report.py" "$@"
