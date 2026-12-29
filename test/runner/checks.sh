#!/usr/bin/env bash
# The static checks over this repo's files, for test/run: one version everywhere, bash's own parser, ruff, shellcheck
# and shfmt. shellcheck takes a third of a second a file, so a run of yours gives it the shell files that differ from
# origin/main and did not pass before as they are now (not_passed_yet), and CI=true gives it all of them.
# With CHECK_ONLY naming a file of paths (a plain test/run: the changed files), every check reads those files only.
# Prints what they found and a FAIL line for each that found something.
# git is asked for the files once, and `$(exec ...)` stands where $(...) is a process more: the tests start this too.
set -u
case "$0" in */*) cd "${0%/*}/../.." || exit 2 ;; *) cd ../.. || exit 2 ;; esac

NOTED=test/results/linters # `<package>==<version> <its program>`: where uvx keeps the pinned linters here
FAILED=0

fail() {
  echo "FAIL $*"
  FAILED=1
}

# load_files: sets files (what git knows here, or of it what CHECK_ONLY names), shell (the shell scripts in it, by their
# ending or their first line) and new (the untracked ones, each on a line of its own)
load_files() {
  local kind file
  files=() shell=() new=$'\n'
  if [ -n "${CHECK_ONLY:-}" ]; then # test/run took these from git
    while IFS= read -r file; do [ ! -f "$file" ] || files+=("$file"); done < "$CHECK_ONLY"
  else
    while IFS=' ' read -r kind file; do
      [ -f "$file" ] || continue
      files+=("$file")
      [ "$kind" != '?' ] || new+="$file"$'\n'
    done < <(exec git -c core.quotePath=false ls-files -t --cached --others --exclude-standard)
  fi
  for file in ${files[@]+"${files[@]}"}; do
    case "$file" in
      *.sh | *.bash | *.bats) shell+=("$file") ;;
      *.*) ;;
      *) by_first_line "$file" ;;
    esac
  done
}

# by_first_line <file>: a file without an ending is a shell script when its first line says so
by_first_line() {
  local first=""
  IFS= read -r first 2> /dev/null < "$1"
  case "$first" in '#!'*sh) shell+=("$1") ;; esac
}

# linter <program> <package>==<version>: puts the words that start it in `tool`: the pinned one uvx has, else the one on
# PATH. uvx is asked once where it keeps it: it is two processes and a look at its cache in front of each start.
linter() {
  local pin="" at="" kept=""
  if [ -f "$NOTED" ]; then
    while read -r pin at; do
      [ "$pin" = "$2" ] || continue
      [ ! -x "$at" ] || kept="$at"
    done < "$NOTED"
  fi
  if [ -z "$kept" ] && command -v uvx > /dev/null 2>&1; then
    kept=$(exec uvx --from "$2" python -c 'import shutil, sys; print(shutil.which(sys.argv[1]) or "")' "$1" 2> /dev/null)
    kept="${kept%$'\r'}"
    if [ -x "$kept" ]; then
      [ -d "${NOTED%/*}" ] || mkdir -p "${NOTED%/*}"
      echo "$2 $kept" >> "$NOTED"
    else
      kept=""
    fi
  fi
  if [ -n "$kept" ]; then
    tool=("$kept")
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
  local file scripts=()
  for file in ${shell[@]+"${shell[@]}"}; do
    case "$file" in *.bats) ;; *) scripts+=("$file") ;; esac
  done
  [ ${#scripts[@]} -gt 0 ] || return 0
  ! awk 'FNR == 1 && NR > 1 { print "" } { print }' "${scripts[@]}" | bash -n 2> /dev/null || return 0
  for file in "${scripts[@]}"; do
    bash -n "$file" || fail "bash -n $file"
  done
}

check_python() {
  local file python=(.)
  if [ -n "${CHECK_ONLY:-}" ]; then
    python=()
    for file in ${files[@]+"${files[@]}"}; do
      case "$file" in *.py) python+=("$file") ;; esac
    done
    [ ${#python[@]} -gt 0 ] || return 0
  fi
  linter ruff ruff==0.17.8 || return
  "${tool[@]}" check --quiet --force-exclude "${python[@]}" || fail "ruff check"
  "${tool[@]}" format --quiet --check --force-exclude "${python[@]}" || fail "ruff format: run uvx --from ruff==0.17.8 ruff format"
}

# differing: sets changed, those of `ours` that differ from the merge-base with origin/main or are new; all of them with
# CI=true or without an origin/main. git is asked once for all files: once a file took 3 s of a run
differing() {
  local base file differ
  changed=("${ours[@]}")
  [ -z "${CHECK_ONLY:-}" ] || return 0 # already the changed ones
  # test/run asked git for the merge-base already (TEST_BASE, empty without an origin/main)
  if [ "${CI:-}" = true ] || ! base="${TEST_BASE-$(exec git merge-base HEAD origin/main 2> /dev/null)}" || [ -z "$base" ]; then
    return 0
  fi
  differ="$new$(exec git -c core.quotePath=false diff --name-only --no-renames "$base")"$'\n'
  changed=()
  for file in "${ours[@]}"; do
    [[ $differ != *$'\n'"$file"$'\n'* ]] || changed+=("$file")
  done
}

# in_parts <file>...: shellcheck over the files, in PARTS processes. It uses one core, and with other programs running a
# process gets only its share of one: over the changed files of a branch (4 s of processor time) one process took 19 s
# where four took 4. Each file goes to the part with the fewest bytes so far; what they said is printed in turn, and it
# is 1 when a part found something.
PARTS=12
in_parts() {
  local file size i least parts=$PARTS found=0 bytes=() pids=() group=() IFS=$' \t\n'
  if [ $# -eq 1 ]; then
    "${tool[@]}" --severity=warning "$1"
    return
  fi
  [ $# -ge "$parts" ] || parts=$#
  for ((i = 0; i < parts; i++)); do bytes[i]=0 group[i]=""; done
  while read -r size file; do
    [ "$file" != total ] || continue
    least=0
    for ((i = 1; i < parts; i++)); do [ "${bytes[i]}" -ge "${bytes[least]}" ] || least=$i; done
    bytes[least]=$((bytes[least] + size))
    group[least]="${group[least]}$file"$'\n'
  done < <(wc -c "$@" | sort -rn)
  for ((i = 0; i < parts; i++)); do
    # shellcheck disable=SC2086  # one file a line, split here
    (IFS=$'\n' && set -f && exec "${tool[@]}" --severity=warning ${group[i]}) > "$said/part-$i" 2>&1 &
    pids+=($!)
  done
  for ((i = 0; i < parts; i++)); do
    wait "${pids[i]}" || found=1
    [ ! -s "$said/part-$i" ] || cat "$said/part-$i"
  done
  return "$found"
}

# not_passed_yet <version>: takes out of `changed` the files shellcheck found nothing in before, when they and the files
# they name are as they were then (unchanged.py). The list is in the user's cache folder, so every clone here reads it.
# CI=true reads them all, and so does a shellcheck from PATH, whose version nobody asked.
PASSED="${XDG_CACHE_HOME:-${HOME:-}/.cache}/claude-config-tests/shellcheck-passed"
not_passed_yet() {
  local file left=() count=${#changed[@]}
  [ "${CI:-}" != true ] && [ "${tool[0]}" != shellcheck ] || return 0
  [ -d "${PASSED%/*}" ] || mkdir -p "${PASSED%/*}" 2> /dev/null || return 0
  printf '%s\n' "${shell[@]}" > "$said/shell-files"
  printf '%s\n' "${changed[@]}" > "$said/asked"
  python3 test/runner/unchanged.py "$PASSED" "$1" "$said/keys" "$said/shell-files" < "$said/asked" > "$said/left" || return 0
  while IFS= read -r file; do left+=("${file%$'\r'}"); done < "$said/left"
  changed=(${left[@]+"${left[@]}"})
  [ ${#changed[@]} -eq "$count" ] ||
    echo "shellcheck: $((count - ${#changed[@]})) of them passed before as they are now, ${#changed[@]} left to read"
}

check_shell() {
  local changed=()
  if [ ${#ours[@]} -eq 0 ]; then # a plain run that changed no shell file; bash 3.2 calls an empty array unbound
    echo "shellcheck: 0 shell files"
    return 0
  fi
  differing
  if [ -n "${CHECK_ONLY:-}" ]; then
    echo "shellcheck: ${#ours[@]} shell files, those that changed: ${ours[*]}"
  elif [ ${#changed[@]} -eq ${#ours[@]} ]; then
    echo "shellcheck: all ${#ours[@]} shell files"
  else
    echo "shellcheck: ${#changed[@]} of ${#ours[@]} shell files, those that differ from origin/main:${changed[*]:+ ${changed[*]}}"
  fi
  if [ ${#changed[@]} -gt 0 ] && linter shellcheck shellcheck-py==0.12.0.1; then
    not_passed_yet shellcheck-py==0.12.0.1
    [ ${#changed[@]} -gt 0 ] || return 0
    if ! in_parts "${changed[@]}"; then
      fail shellcheck
    elif [ -s "$said/keys" ]; then
      printf '%s\n' "$(< "$said/keys")" >> "$PASSED"
    fi
  fi
}

check_layout() {
  if [ ${#ours[@]} -gt 0 ] && linter shfmt shfmt-py==4.3.0; then
    "${tool[@]}" -d -i 2 -ci -sr "${ours[@]}" || fail shfmt
  fi
}

# pyproject.toml, uv.lock and the changelog's top released heading name one version (the script prints its own FAIL lines)
check_version() {
  local file relevant=""
  [ -f scripts/release/check-version.sh ] || return 0
  [ -n "${CHECK_ONLY:-}" ] || relevant=1
  for file in ${files[@]+"${files[@]}"}; do
    case "$file" in pyproject.toml | uv.lock | CHANGELOG.md | scripts/release/check-version.sh) relevant=1 ;; esac
  done
  [ -z "$relevant" ] || bash scripts/release/check-version.sh > /dev/null || FAILED=1
}

# the checks go side by side, each a shell of its own that ends 1 when it found something; what they said is printed in
# the order of their names here
main() {
  local tool=() ours=() files shell new said file check checks="version syntax python shell layout" pids=()
  load_files
  for file in ${shell[@]+"${shell[@]}"}; do
    # the user's to change, so nothing here asks for another layout of them
    case "$file" in hooks/usage-guard/* | test/quick/* | test/machine/*) ;; *) ours+=("$file") ;; esac
  done
  # test/run names a folder of its own, which it removes itself
  said="${CHECK_FOLDER:-}"
  [ -n "$said" ] || said="$(exec mktemp -d "${TMPDIR:-/tmp}/checks.XXXXXX")" || exit 2
  for check in $checks; do
    {
      "check_$check"
      exit "$FAILED"
    } > "$said/$check" 2>&1 &
    pids+=($!)
  done
  for check in "${pids[@]}"; do wait "$check" || FAILED=1; done
  for check in $checks; do
    while IFS= read -r file; do printf '%s\n' "$file"; done < "$said/$check"
  done
  [ -n "${CHECK_FOLDER:-}" ] || rm -rf "${said:?}"
  [ "$FAILED" = 0 ] || [ ! -f "$NOTED" ] || rm -f "$NOTED"
}

main 2>&1
