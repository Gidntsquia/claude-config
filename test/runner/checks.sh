#!/usr/bin/env bash
# The static checks over this repo's files, for test/run: one version everywhere, bash's own parser, ruff, shellcheck
# and shfmt. shellcheck takes a third of a second a file, so a run of yours gives it the shell files that differ from
# origin/main, and CI=true gives it all of them.
# With CHECK_ONLY naming a file of paths (a plain test/run: the changed files), every check reads those files only.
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
  done < <(listed "$@")
}

# listed [<pathspec>...]: the files git knows here; with CHECK_ONLY only those its file names
listed() {
  if [ -n "${CHECK_ONLY:-}" ]; then
    git ls-files --cached --others --exclude-standard -- "$@" | grep -Fx -f "$CHECK_ONLY"
  else
    git ls-files --cached --others --exclude-standard -- "$@"
  fi
}

# linter <program> <package>==<version>: puts the words that start it in `tool`: uvx's pinned one, else the one on PATH
# A pinned linter that uvx started once here is noted in test/results/linters and not asked for its version again:
# the three questions were half a second of every run. A FAIL forgets the note (main).
linter() {
  if grep -qxF "$2" "$NOTED" 2> /dev/null; then
    tool=(uvx --from "$2" "$1")
  elif uvx --from "$2" "$1" --version > /dev/null 2>&1; then
    tool=(uvx --from "$2" "$1")
    mkdir -p "${NOTED%/*}" && echo "$2" >> "$NOTED"
  elif command -v "$1" > /dev/null 2>&1; then
    tool=("$1")
  else
    echo "skipped: $1 not installed"
    return 1
  fi
}

# bash reads all the files as one first: a start of bash a file took a second of a run. Only when that finds something
# is each read alone, to name it.
check_syntax() {
  local file files=()
  while IFS= read -r file; do
    case "$file" in *.bats) continue ;; esac
    files+=("$file")
  done < <(shell_files)
  [ ${#files[@]} -gt 0 ] || return 0
  ! awk 'FNR == 1 && NR > 1 { print "" } { print }' "${files[@]}" | bash -n 2> /dev/null || return 0
  for file in "${files[@]}"; do
    bash -n "$file" || echo "FAIL bash -n $file"
  done
}

check_python() {
  local file files=(.)
  if [ -n "${CHECK_ONLY:-}" ]; then
    files=()
    while IFS= read -r file; do
      [ ! -f "$file" ] || files+=("$file")
    done < <(grep '\.py$' "$CHECK_ONLY")
    [ ${#files[@]} -gt 0 ] || return 0
  fi
  linter ruff ruff==0.17.8 || return
  "${tool[@]}" check --quiet --force-exclude "${files[@]}" || echo "FAIL ruff check"
  "${tool[@]}" format --quiet --check --force-exclude "${files[@]}" || echo "FAIL ruff format: run uvx --from ruff==0.17.8 ruff format"
}

# differing <file...>: those of them that differ from the merge-base with origin/main, or are new; all of them with
# CI=true or without an origin/main. git is asked once for all files: once a file took 3 s of a run
differing() {
  local base changed
  if [ -n "${CHECK_ONLY:-}" ]; then # already the changed ones
    printf '%s\n' "$@"
    return
  fi
  # test/run asked git for the merge-base already (TEST_BASE, empty without an origin/main)
  if [ "${CI:-}" = true ] || ! base="${TEST_BASE-$(git merge-base HEAD origin/main 2> /dev/null)}" || [ -z "$base" ]; then
    printf '%s\n' "$@"
    return
  fi
  changed="$(
    git diff --name-only --no-renames "$base"
    git ls-files --others --exclude-standard
  )"
  printf '%s\n' "$@" | grep -Fx -e "$changed"
}

check_shell() {
  local file files=() changed=()
  while IFS= read -r file; do
    files+=("$file")
  done < <(shell_files "${NOT_OURS[@]}")
  if [ ${#files[@]} -eq 0 ]; then # a plain run that changed no shell file; bash 3.2 calls an empty array unbound
    echo "shellcheck: 0 shell files"
    return 0
  fi
  while IFS= read -r file; do
    changed+=("$file")
  done < <(differing "${files[@]}")
  if [ -n "${CHECK_ONLY:-}" ]; then
    echo "shellcheck: ${#files[@]} shell files, those that changed: ${files[*]}"
  elif [ ${#changed[@]} -eq ${#files[@]} ]; then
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
  [ -z "${CHECK_ONLY:-}" ] || grep -qxE 'pyproject\.toml|uv\.lock|CHANGELOG\.md|scripts/release/check-version\.sh' "$CHECK_ONLY" || return 0
  bash scripts/release/check-version.sh > /dev/null
}

main() {
  local tool=()
  check_version
  check_syntax
  check_python
  check_shell
}

NOTED=test/results/linters
found="$(main)"
[ -z "$found" ] || printf '%s\n' "$found"
case "$found" in FAIL\ * | *$'\n'FAIL\ *) rm -f "$NOTED" ;; esac
