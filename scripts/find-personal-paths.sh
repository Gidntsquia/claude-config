#!/usr/bin/env bash
# usage: find-personal-paths.sh [clone]   Lists every installed file of the clone that still names a person's home
# folder or the old trip folder. A tracked file prints as its path and makes the exit code 1 (it would be pushed).
# A file git does not track prints as `WARN <path>` and does not fail: it is yours and stays on this machine.
# Prints nothing and exits 0 when the clone is clean.
# Installed files = the clone minus .git, wiki/, archive/, plans/, examples/, agents/evals/ (and git-ignored files
# when the clone is a git checkout).
set -u

NOT_INSTALLED='^(wiki|archive|plans|examples|agents/evals|\.git)/'
# /Users/Shared is no person's
PERSONAL=(-e "jax""on" -e "/Us""ers/[^S]" -e "/Us""ers/S[^h]" -e "/ho""me/" -e "september""-trip") # in two pieces, so this file does not match

MANY=400 # files one grep gets: a command line on Windows holds 32,000 characters

# list_matches <prefix>: print <prefix><file> for each file on stdin that names one, and exit 1 on any. One grep for
# many files: a process per file is slow on Windows, and xargs on a Mac costs thirty.
list_matches() {
  local file from files=() found=0
  while IFS= read -r file; do
    [[ $file =~ $NOT_INSTALLED ]] || files+=("$file")
  done
  for ((from = 0; from < ${#files[@]}; from += MANY)); do
    while IFS= read -r file; do
      echo "$1$file"
      found=1
    done < <(exec grep -Ils "${PERSONAL[@]}" -- /dev/null "${files[@]:from:MANY}")
  done
  return "$found"
}

cd "${1:-$(dirname "${BASH_SOURCE[0]}")/..}" || exit 2
if [ -e .git ] && command -v git > /dev/null 2>&1; then
  list_matches "WARN " < <(exec git -c core.quotePath=false ls-files --others --exclude-standard)
  list_matches "" < <(exec git -c core.quotePath=false ls-files --cached)
else
  find . -path ./.git -prune -o -type f -print | sed 's|^\./||' | list_matches ""
fi
