#!/usr/bin/env bash
# The sessions a stop killed, one line each: see find_sessions.py.
exec python3 -I "$(dirname "${BASH_SOURCE[0]}")/find_sessions.py" "$@"
