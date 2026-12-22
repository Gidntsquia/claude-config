#!/bin/bash
# usage: bash restore.sh        (run it from anywhere; it works from where this file is)
# Copies the plans text of this branch into the project folders beside this checkout: <project>/plans here goes to
# ../<project>/plans there. A project folder that is missing is made. A file of yours that differs from the branch's
# stays, and its path is printed as `kept yours: <path>`. claude-config's memory notes go to the folder Claude Code
# derives from that clone's path. Works under macOS's /bin/bash 3.2.
set -u

HERE="$(cd "$(dirname "$0")" && pwd -P)"
BESIDE="$(dirname "$HERE")"
copied=0
kept=0

# copy_tree <from folder> <to folder>: every file under <from>, keeping a file of yours that differs
copy_tree() {
  local from="$1" to="$2" file target
  while IFS= read -r file; do
    target="$to/${file#"$from"/}"
    mkdir -p "$(dirname "$target")"
    if [ -e "$target" ] && ! cmp -s "$file" "$target"; then
      echo "kept yours: $target"
      kept=$((kept + 1))
    else
      cp -p "$file" "$target"
      copied=$((copied + 1))
    fi
  done << LIST
$(find "$from" -type f)
LIST
}

for folder in "$HERE"/*/; do
  folder="${folder%/}"
  project="$(basename "$folder")"
  [ -d "$folder/plans" ] || continue
  before=$copied
  copy_tree "$folder/plans" "$BESIDE/$project/plans"
  echo "$project: $((copied - before)) files into $BESIDE/$project/plans"
done

if [ -d "$HERE/claude-config/memory" ] && [ -d "$BESIDE/claude-config" ]; then
  clone="$(cd "$BESIDE/claude-config" && pwd -P)"
  memory="$HOME/.claude/projects/$(printf '%s' "$clone" | sed 's/[^A-Za-z0-9]/-/g')/memory"
  before=$copied
  copy_tree "$HERE/claude-config/memory" "$memory"
  echo "memory: $((copied - before)) files into $memory"
fi

echo "restored $copied files, kept $kept of yours"
