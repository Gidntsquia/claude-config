#!/bin/bash
# usage: bash save.sh        (on the Mac, before the trip home)
# The return trip of restore.sh: copies the .md files under ../<project>/plans back into this checkout for every
# project folder the branch has, and claude-config's memory notes, then commits and pushes branch mac-handoff.
# A file that matches a line of secret-patterns.txt is left out and named. Nothing is deleted from the branch.
# Works under macOS's /bin/bash 3.2. On the PC: `git fetch origin mac-handoff`, check it out and run restore.sh.
set -u

HERE="$(cd "$(dirname "$0")" && pwd -P)"
BESIDE="$(dirname "$HERE")"
saved=0
left=0

# save_tree <from folder> <to folder> <name pattern>
save_tree() {
  local from="$1" to="$2" pattern="$3" file target
  [ -d "$from" ] || return 0
  while IFS= read -r file; do
    [ -n "$file" ] || continue
    if grep -E -I -q -f "$HERE/secret-patterns.txt" "$file"; then
      echo "left out (matched a secret pattern): $file"
      left=$((left + 1))
      continue
    fi
    target="$to/${file#"$from"/}"
    cmp -s "$file" "$target" && continue
    mkdir -p "$(dirname "$target")"
    cp -p "$file" "$target"
    saved=$((saved + 1))
  done << LIST
$(find "$from" -type f -name "$pattern" -size -1024k)
LIST
}

for folder in "$HERE"/*/; do
  folder="${folder%/}"
  project="$(basename "$folder")"
  [ -d "$folder/plans" ] || continue
  save_tree "$BESIDE/$project/plans" "$folder/plans" '*.md'
done
if [ -d "$BESIDE/claude-config" ]; then
  clone="$(cd "$BESIDE/claude-config" && pwd -P)"
  save_tree "$HOME/.claude/projects/$(printf '%s' "$clone" | sed 's/[^A-Za-z0-9]/-/g')/memory" "$HERE/claude-config/memory" '*.md'
fi

echo "saved $saved changed files, left out $left"
cd "$HERE" || exit 1
git add -A . || exit 1
if git diff --cached --quiet; then
  echo "nothing new to commit"
  exit 0
fi
git commit -q -m "plans text from the Mac, $(date +%F)" || exit 1
git push origin HEAD:mac-handoff && echo "pushed to mac-handoff"
