# shellcheck shell=bash disable=SC2034,SC2154  # RC and OUT are for the suite's cases, T and VERBOSE are the suite's
# Sourced by the copy of the guard's suite that suite.sh makes: its hook(), answered by hook_driver.py, which that copy
# starts as the coprocess DRV (macOS's bash 3.2, which checks this file's syntax, has no `coproc`).

# hook <agent type> <tool> <cwd> <key=value>... [-- <more hook arguments>]: the exit status in RC, what it said in OUT
hook() {
  if [ "${HOOK_PROC:-0}" = 1 ]; then
    hook_proc "$@"
    return 0
  fi
  local at="$1" tool="$2" cwd="$3" fields=() extra=()
  shift 3
  while [ $# -gt 0 ]; do
    if [ "$1" = -- ]; then
      shift
      extra=("$@")
      break
    fi
    fields+=("$1")
    shift
  done
  printf '%s\0' "$PWD" "$at" "$tool" "$cwd" "${SESSION:-s1}" "${AGENT_ID:-}" "${EVENT:-PreToolUse}" "${LIVE:-0}" \
    "${#fields[@]}" "${fields[@]}" "${extra[@]}" > "$T/req"
  echo go >&"${DRV[1]}"
  if IFS= read -r RC <&"${DRV[0]}"; then
    OUT=$(< "$T/rep")
  else
    RC=99
    OUT="the hook driver stopped: $(cat "$T/driver.err")"
  fi
  if [ "$VERBOSE" = 1 ] && [ -n "$OUT" ]; then echo "      [$RC] $OUT"; fi
}
