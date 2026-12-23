#!/usr/bin/env bash
# usage: scripts/login-check.sh [--fix]      on WSL and macOS; the options it points at are in docs/login.md
# Why Claude Code asks to log in again: prints the facts about this machine's login, then one last line with the cause
# found and its fix, and adds one line to ~/.claude/login-check.log. It never reads or prints a token.
#   --fix   moves a leftover refresh lock aside, only while no claude runs (exit 1 and nothing changed otherwise)
exec python3 "$(dirname "${BASH_SOURCE[0]}")/login_check.py" "$@"
