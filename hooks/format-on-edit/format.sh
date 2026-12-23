#!/usr/bin/env bash
# A PostToolUse hook for Edit and Write: formats the file that was just edited, a Python file with `ruff format` and a
# shell file with shfmt. It says nothing and always exits 0: no formatter, a file it does not know, a formatter that
# fails or a file of the usage guard (the user's to lay out) all leave the file as it is.
# The formatter is the one on PATH, else the pinned one uvx already holds (test/runner/checks.sh pins the same two);
# --offline, so an edit never waits on a download. FORMAT_ON_EDIT_SHFMT holds shfmt's layout flags.
set -u

RUFF=ruff==0.17.8
SHFMT=shfmt-py==4.3.0

# edited_file: set file to tool_input.file_path of the hook's JSON on stdin; no program is started for it
edited_file() {
  local input="" pattern='"file_path"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
  IFS= read -r -d '' input || true
  file=""
  [[ $input =~ $pattern ]] || return 1
  file="${BASH_REMATCH[1]}"
  file="${file//\\\"/\"}"
  file="${file//\\\//\/}"
  file="${file//\\\\/\\}"
}

# kind_of <file>: print python or shell, by the ending, else by the first line; nothing for any other file
kind_of() {
  local first=""
  case "${1##*/}" in
    *.py) echo python ;;
    *.sh | *.bash | *.bats) echo shell ;;
    *.*) ;;
    *)
      IFS= read -r first < "$1" 2> /dev/null
      case "$first" in
        '#!'*python*) echo python ;;
        '#!'*sh) echo shell ;;
      esac
      ;;
  esac
}

# format_with <program> <package>==<version> <argument>...: PATH's program, and uvx's pinned one when that is missing
# or fails (a project's config can ask for a version PATH does not have)
format_with() {
  local program="$1" package="$2"
  shift 2
  if command -v "$program" > /dev/null 2>&1 && "$program" "$@" > /dev/null 2>&1; then
    return 0
  fi
  command -v uvx > /dev/null 2>&1 || return 0
  uvx --offline --from "$package" "$program" "$@" > /dev/null 2>&1
  return 0
}

main() {
  local file flags
  edited_file || exit 0
  [ -f "$file" ] || exit 0
  case "$file" in */hooks/usage-guard/*) exit 0 ;; esac
  case "$(kind_of "$file")" in
    python) format_with ruff "$RUFF" format --quiet --force-exclude -- "$file" ;;
    shell)
      read -ra flags <<< "${FORMAT_ON_EDIT_SHFMT:--i 2 -ci -sr}"
      format_with shfmt "$SHFMT" -w "${flags[@]}" -- "$file"
      ;;
  esac
  exit 0
}

main
