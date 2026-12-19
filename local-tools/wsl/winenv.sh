#!/bin/bash
# Source this from a WSL script to get the Windows user's folders without naming the user:
#   WIN_HOME (%USERPROFILE% as a WSL path), WIN_HOME_W (%USERPROFILE% as a Windows path), WIN_LOCALAPPDATA and
#   WIN_PROGRAMFILES (WSL paths). Asked from cmd.exe once, then kept in ~/.cache/claude-config/winenv.
# It also holds the call of winctl.ps1 (below; evsession.sh must be sourced too). Run it directly to print the values.

windows_variable() {
  local value
  value="$(cmd.exe /C "echo %$1%" 2> /dev/null)"
  printf '%s' "${value//$'\r'/}"
}

load_windows_folders() {
  local cache="${XDG_CACHE_HOME:-$HOME/.cache}/claude-config/winenv" home
  if [ ! -s "$cache" ]; then
    home="$(windows_variable USERPROFILE)"
    # cmd.exe gives back "%USERPROFILE%" when there is no such variable
    if [ -n "$home" ] && [ "${home#%}" = "$home" ]; then
      mkdir -p "${cache%/*}"
      printf 'WIN_HOME_W=%q\nWIN_HOME=%q\nWIN_LOCALAPPDATA=%q\nWIN_PROGRAMFILES=%q\n' "$home" "$(wslpath "$home")" \
        "$(wslpath "$(windows_variable LOCALAPPDATA)")" "$(wslpath "$(windows_variable ProgramFiles)")" > "$cache"
    fi
  fi
  # shellcheck source=/dev/null
  if [ -s "$cache" ]; then . "$cache"; fi
}

# winctl_session: what every call of winctl.ps1 needs, this session's list of the windows it opened. No session: exit 1.
winctl_session() {
  local state
  state=$(ev_state_dir create) || return 1
  EVSHOW_LAUNCHED="$(wslpath -w "$state/launched.txt")"
  # shellcheck disable=SC2034  # used by the scripts that source this file
  WINCTL=(powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(wslpath -w "$HOME/.claude/local-tools/winctl.ps1")")
  export EVSHOW_LAUNCHED WSLENV="EVSHOW_LAUNCHED:EVSHOW_BEHIND:WINCTL_LINE${WSLENV:+:$WSLENV}"
}

# winctl_request <action> [argument...]: what the next "${WINCTL[@]}" is to do. One variable, not arguments, because
# powershell -File takes a negative number for a switch; split on 0x1F because a title, a path or a URL may hold a '|'.
winctl_request() {
  local IFS=$'\x1f'
  export WINCTL_LINE="$*"
}

load_windows_folders
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  [ -n "${WIN_HOME:-}" ] || {
    echo "winenv.sh: cmd.exe gave no %USERPROFILE% (not WSL?)" >&2
    exit 1
  }
  printf 'WIN_HOME=%s\nWIN_HOME_W=%s\nWIN_LOCALAPPDATA=%s\nWIN_PROGRAMFILES=%s\n' \
    "$WIN_HOME" "$WIN_HOME_W" "$WIN_LOCALAPPDATA" "$WIN_PROGRAMFILES"
fi
