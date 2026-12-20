#!/usr/bin/env bash
# Where each session of candidates.tsv goes in tmux: see plan.py.
exec python3 -I "$(dirname "${BASH_SOURCE[0]}")/plan.py" "$@"
