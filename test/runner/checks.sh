#!/usr/bin/env bash
# The static checks over this repo's files, for test/run: one version everywhere, bash's own parser, ruff, shellcheck
# and shfmt. shellcheck takes a third of a second a file, so a run of yours gives it the shell files that differ from
# origin/main, and CI=true gives it all of them.
# Prints what they found and a FAIL line for each that found something.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 2

# the user's to change, so nothing here asks for another layout of them
NOT_OURS=(':!hooks/usage-guard' ':!test/quick' ':!test/machine')

# shell_files [<pathspec>...]: the shell scripts git knows here, by their ending or their first line
shell_files() {
  local file first
  while IFS= read -r file; do
    [ -f "$file" ] || continue
    case "$file" in
      *.sh | *.bash | *.bats) echo "$file" ;;
      *.*) ;;
      *)
        first=""
        IFS= read -r first 2> /dev/null < "$file"
        case "$first" in '#!'*sh) echo "$file" ;; esac
        ;;
    esac
  done < <(git ls-files --cached --others --exclude-standard -- "$@")
}

# linter <program> <package>==<version>: puts the words that start it in `tool`: uvx's pinned one, else the one on PATH
linter() {
  if uvx --from "$2" "$1" --version > /dev/null 2>&1; then
    tool=(uvx --from "$2" "$1")
  elif command -v "$1" > /dev/null 2>&1; then
    tool=("$1")
  else
    echo "skipped: $1 not installed"
    return 1
  fi
}

check_syntax() {
  local file
  while IFS= read -r file; do
    case "$file" in *.bats) continue ;; esac
    bash -n "$file" || echo "FAIL bash -n $file"
  done < <(shell_files)
}

check_python() {
  linter ruff ruff==0.17.8 || return
  "${tool[@]}" check --quiet . || echo "FAIL ruff check"
  "${tool[@]}" format --quiet --check . || echo "FAIL ruff format: run uvx --from ruff==0.17.8 ruff format"
}

# differing <file...>: those of them that differ from the merge-base with origin/main, or are new; all of them with
# CI=true or without an origin/main. git is asked once for all files: once a file took 3 s of a run
differing() {
  local base changed
  if [ "${CI:-}" = true ] || ! base="$(git merge-base HEAD origin/main 2> /dev/null)"; then
    printf '%s\n' "$@"
    return
  fi
  changed="$(
    git diff --name-only "$base"
    git ls-files --others --exclude-standard
  )"
  printf '%s\n' "$@" | grep -Fx -e "$changed"
}

check_shell() {
  local file files=() changed=()
  while IFS= read -r file; do
    files+=("$file")
  done < <(shell_files "${NOT_OURS[@]}")
  while IFS= read -r file; do
    changed+=("$file")
  done < <(differing "${files[@]}")
  if [ ${#changed[@]} -eq ${#files[@]} ]; then
    echo "shellcheck: all ${#files[@]} shell files"
  else
    echo "shellcheck: ${#changed[@]} of ${#files[@]} shell files, those that differ from origin/main:${changed[*]:+ ${changed[*]}}"
  fi
  if [ ${#changed[@]} -gt 0 ] && linter shellcheck shellcheck-py==0.12.0.1; then
    "${tool[@]}" --severity=warning "${changed[@]}" || echo "FAIL shellcheck"
  fi
  if linter shfmt shfmt-py==4.3.0; then
    "${tool[@]}" -d -i 2 -ci -sr "${files[@]}" || echo "FAIL shfmt"
  fi
}

# pyproject.toml, uv.lock and the changelog's top released heading name one version (the script prints its own FAIL lines)
check_version() {
  bash scripts/release/check-version.sh > /dev/null
}

main() {
  local tool=()
  check_version
  check_syntax
  check_python
  check_shell
}

main
