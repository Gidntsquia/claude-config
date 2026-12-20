# shellcheck shell=bash
# Updating an install that has the user's own edits: the "dirty" start state and its checks, for rehearsal.sh.
# Source install-lib.bash first. "He" is the sample user. Globals, set by the caller: HOME (his throwaway home), CLONE
# (his clone, not made yet), START (the release he has), TARGET_CLONE and TARGET (the release under test: a clone and
# its commit).

HIS_RULE="- my own rule: say which file you changed"
HIS_NOTE="My own note for the helper: I work in Eastern time."
HIS_COMMITTED_LINE="My own reminder, committed: plans stay under two pages."
HIS_SETTINGS='{"model": "opus", "cleanupPeriodDays": 365, "permissions": {"deny": ["Bash(rm -rf:*)"]}, "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "echo my-own-settings-hook >/dev/null"}]}]}}'

his_settings() { python3 "$REPO/scripts/release/his_settings.py" "$@"; }

# make_target <folder>: a clone whose HEAD holds this clone's HEAD plus its uncommitted files (the release under test);
# nothing is written to this one. Sets TARGET_CLONE and TARGET.
make_target() {
  TARGET_CLONE="$1"
  git clone -q "$REPO" "$1" && git -C "$1" checkout -q "$(git -C "$REPO" rev-parse HEAD)" || return 1
  copy_present_files "$1" && remove_deleted_files "$1" || return 1
  git -C "$1" add -A
  git -C "$1" diff --cached --quiet ||
    git -C "$1" -c user.name=test -c user.email=test@example.com commit -qm "working tree" || return 1
  TARGET="$(git -C "$1" rev-parse HEAD)"
}

# --- the start state ---

# install_start_release: his clone on main at the start release, with the release under test fetched and waiting, and
# installed by its own install.sh over a settings file that is his
install_start_release() {
  local output status
  git clone -q "$REPO" "$CLONE" &&
    git -C "$CLONE" fetch -q "$TARGET_CLONE" HEAD &&
    git -C "$CLONE" checkout -q -B main "$START" || return 1
  git config --file "$HOME/.gitconfig" user.name "Sample Brother"
  git config --file "$HOME/.gitconfig" user.email "brother@example.com"
  printf '%s\n' "$HIS_SETTINGS" > "$HOME/.claude/settings.json"
  # shellcheck disable=SC2088 # install.sh expands the ~ itself
  output="$(cd "$CLONE" && ./install.sh --projects '~/files' --terminal --statusline squid --settings merge 2>&1)"
  status=$?
  indented <<< "$output"
  expect "dirty: the install.sh of $START exits 0 (got $status)" test "$status" = 0
  expect "dirty: the clone is clean after that install" test -z "$(git -C "$CLONE" status --porcelain 2>&1)"
  expect "dirty: his settings file is his own copy, not a link" is_real_file "$HOME/.claude/settings.json"
  # v1.2.1's installer kept a settings.json.pre-link copy; whatever is there now is the old release's doing
  list_backups > "$HOME/orig/backups"
}

is_real_file() { [ -f "$1" ] && [ ! -L "$1" ]; }
is_real_folder() { [ -d "$1" ] && [ ! -L "$1" ]; }
list_backups() { find "$HOME" -name '*.pre-link*' | LC_ALL=C sort; }

# live_in_home: session files, the prompt history and a plugins folder; copies of them in ~/orig
live_in_home() {
  local claude="$HOME/.claude" his_home="/ho""me/him" # in two halves: no home path in this file
  local game="$claude/projects/-home-him-files-my-game" config="$claude/projects/-home-him-files-claude-config"
  local plugin="$claude/plugins/cache/his-market/his-plugin/1.0.0/skills/greet"
  mkdir -p "$game" "$config" "$plugin"
  cat > "$game/11111111-aaaa-4bbb-8ccc-000000000001.jsonl" << 'JSONL'
{"type":"user","sessionId":"11111111-aaaa-4bbb-8ccc-000000000001","message":{"role":"user","content":"add a jump button"}}
{"type":"assistant","sessionId":"11111111-aaaa-4bbb-8ccc-000000000001","message":{"role":"assistant","content":[{"type":"text","text":"Added."}]}}
JSONL
  cat > "$config/22222222-aaaa-4bbb-8ccc-000000000002.jsonl" << 'JSONL'
{"type":"user","sessionId":"22222222-aaaa-4bbb-8ccc-000000000002","message":{"role":"user","content":"why is my status line blank"}}
JSONL
  cat > "$claude/history.jsonl" << JSONL
{"display":"add a jump button","timestamp":1794000000000,"project":"$his_home/files/my-game"}
{"display":"why is my status line blank","timestamp":1794000100000,"project":"$his_home/files/claude-config"}
JSONL
  printf -- '---\nname: greet\ndescription: his own plugin skill\n---\nSay hello.\n' > "$plugin/SKILL.md"
  printf '%s\n' '{"note": "his own file beside the plugins"}' > "$claude/plugins/his-notes.json"
  mkdir -p "$HOME/orig/lived"
  cp -R "$claude/projects" "$claude/history.jsonl" "$claude/plugins" "$HOME/orig/lived/"
}

# commit_his_work: two commits of his own on main, and a side branch with a third: main has diverged from the release
commit_his_work() {
  local ahead
  (
    set -e
    cd "$CLONE"
    mkdir my-scripts
    printf '#!/bin/sh\necho my backup\n' > my-scripts/backup.sh
    git add my-scripts/backup.sh
    git commit -qm "my backup script"
    printf '\n%s\n' "$HIS_COMMITTED_LINE" >> agents/planner.md
    git commit -qam "planner: my own reminder"
    git checkout -q -b my-experiments
    printf 'an idea I am trying\n' > my-experiment.md
    git add my-experiment.md
    git commit -qm "an experiment"
    git checkout -q main
  )
  [ $? = 0 ] || return 1
  git -C "$CLONE" rev-parse HEAD > "$HOME/orig/commit"
  git -C "$CLONE" rev-parse my-experiments > "$HOME/orig/branch"
  ahead="$(git -C "$CLONE" rev-list --count "$TARGET..HEAD")"
  expect "dirty: main has two commits the release lacks, so it has diverged ($ahead)" test "$ahead" = 2
}

# edit_files: uncommitted edits to tracked files, one of them where the release changed the same line, a notes file, and
# a folder of his own where the installer's link was
edit_files() {
  local edit skill="$HOME/.claude/skills/review-skill"
  printf '\n%s\n' "$HIS_RULE" >> "$CLONE/CLAUDE.md"
  printf '\n%s\n' "$HIS_NOTE" >> "$CLONE/agents/helper.md"
  printf 'notes I keep in the clone\n' > "$CLONE/my-notes.md"
  edit="$(his_settings edit "$CLONE/settings.json" "$TARGET_CLONE/settings.json")" || return 1
  echo "     his conflicting edit, settings file $edit"
  expect "dirty: .claude/skills/review-skill is a link before he replaces it" test -L "$skill"
  rm -f "${skill:?}"
  mkdir -p "$skill"
  printf -- '---\nname: review-skill\ndescription: my own review skill\n---\nmine, not a link\n' > "$skill/SKILL.md"
  cp -R "$skill" "$HOME/orig/review-skill"
}

make_start_state() {
  local step
  mkdir -p "$HOME/orig"
  for step in install_start_release live_in_home commit_his_work edit_files; do
    "$step" || {
      bad "dirty: $step stopped"
      return 1
    }
  done
}

# --- the checks after the update ---

holds_line() { grep -qxF -- "$1" "$2"; }

check_his_commits() {
  local own
  expect "dirty: the clone holds the release ($(git -C "$CLONE" rev-parse --short "$TARGET") is an ancestor of HEAD)" \
    git -C "$CLONE" merge-base --is-ancestor "$TARGET" HEAD
  expect "dirty: the clone is on main" test "$(git -C "$CLONE" symbolic-ref --short HEAD)" = main
  expect "dirty: his two commits are still in main's history" \
    git -C "$CLONE" merge-base --is-ancestor "$(cat "$HOME/orig/commit")" HEAD
  own="$(git -C "$CLONE" log --format=%s "$TARGET..HEAD" | grep -c -x -e 'my backup script' -e 'planner: my own reminder')"
  expect "dirty: 'my backup script' and 'planner: my own reminder' are in git log" test "$own" = 2
  expect "dirty: his committed file my-scripts/backup.sh is there" holds_line "echo my backup" "$CLONE/my-scripts/backup.sh"
  expect "dirty: his committed line is still in agents/planner.md" holds_line "$HIS_COMMITTED_LINE" "$CLONE/agents/planner.md"
  expect "dirty: .claude/agents/planner.md shows his committed line too" \
    holds_line "$HIS_COMMITTED_LINE" "$HOME/.claude/agents/planner.md"
  expect "dirty: his branch my-experiments is where he left it" \
    test "$(git -C "$CLONE" rev-parse my-experiments 2>&1)" = "$(cat "$HOME/orig/branch")"
}

check_his_home() {
  local file compared=0 changed=""
  while IFS= read -r file; do
    compared=$((compared + 1))
    cmp -s "$HOME/orig/lived/$file" "$HOME/.claude/$file" || changed+=" $file"
  done < <(cd "$HOME/orig/lived" && find . -type f | sed 's|^\./||')
  expect "dirty: his session files, history.jsonl and plugins folder are byte-identical (changed or gone:$changed)" test -z "$changed"
  expect "dirty: there were 5 such files to compare" test "$compared" = 5
  expect "dirty: .claude's settings file is still his own copy, not a link" is_real_file "$HOME/.claude/settings.json"
  expect "dirty: his settings keys remain (model, cleanupPeriodDays, his deny rule, his hook)" \
    his_settings holds-his "$HOME/.claude/settings.json"
}

check_his_edits() {
  local settings="$CLONE/settings.json" own=(-e my-own-hook -e my-own-tool) marked
  expect "dirty: his line is still in CLAUDE.md" holds_line "$HIS_RULE" "$CLONE/CLAUDE.md"
  expect "dirty: his line is still in agents/helper.md" holds_line "$HIS_NOTE" "$CLONE/agents/helper.md"
  expect "dirty: his untracked notes file is still in the clone" holds_line "notes I keep in the clone" "$CLONE/my-notes.md"
  expect "dirty: git stash list is empty" test -z "$(git -C "$CLONE" stash list 2>&1)"
  expect "dirty: .claude/CLAUDE.md shows his line too" holds_line "$HIS_RULE" "$HOME/.claude/CLAUDE.md"
  expect "dirty: his edit is still in the clone's settings file" grep -q "${own[@]}" "$settings"
  marked="$(grep -l -E '^(<<<<<<< |>>>>>>> |=======$)' "$settings" "$CLONE/CLAUDE.md" "$CLONE/agents/helper.md")"
  expect "dirty: no conflict markers in the files he edited" test -z "$marked"
  expect "dirty: the settings file parses as JSON and holds every value of the release's but the one he changed, with no hook twice" \
    his_settings holds-release "$settings" "$TARGET_CLONE/settings.json"
  expect "dirty: .claude's settings file holds his edit too" grep -q "${own[@]}" "$HOME/.claude/settings.json"
}

# links_outside: the links up to two levels under ~/.claude that do not resolve inside the clone
links_outside() {
  local link folder
  while IFS= read -r link; do
    folder="$(cd "$(dirname "$link")" && cd "$(dirname "$(readlink "$link")")" && pwd -P)"
    case "$folder/" in
      "$CLONE"/*) ;;
      *) printf '%s ' "$link" ;;
    esac
  done < <(find "$HOME/.claude" -maxdepth 2 -type l | grep -v '/debug/')
}

check_links() {
  local skills="$HOME/.claude/skills" skill name outside wrong=""
  expect "dirty: his real folder .claude/skills/review-skill is byte-identical" diff -r "$skills/review-skill" "$HOME/orig/review-skill"
  expect "dirty: ... and is still a real folder, not a link" is_real_folder "$skills/review-skill"
  for skill in "$CLONE"/skills/*/; do
    name="$(basename "$skill")"
    [ "$name" = review-skill ] || { [ -L "$skills/$name" ] && [ "$skills/$name" -ef "$skill" ]; } || wrong+=" $name"
  done
  expect "dirty: every other skill is a link into the clone (not:$wrong)" test -z "$wrong"
  expect "dirty: the agents resolve into the clone" test "$HOME/.claude/agents/planner.md" -ef "$CLONE/agents/planner.md"
  outside="$(links_outside)"
  expect "dirty: every link under .claude points into the clone (not: $outside)" test -z "$outside"
}

check_install() {
  local output status last changed
  output="$(cd "$CLONE" && ./install.sh --check 2>&1)"
  status=$?
  last="$(tail -1 <<< "$output")"
  indented <<< "$output"
  expect "dirty: --check exits 0 and ends 'all checks passed' (got $status, '$last')" test "$status$last" = "0all checks passed"
  expect "dirty: the update made no .pre-link copy (the old installer left $(grep -c . "$HOME/orig/backups"))" \
    test "$(list_backups)" = "$(cat "$HOME/orig/backups")"
  changed="$(git -C "$CLONE" status --porcelain 2>&1 | sed 's/^...//' | LC_ALL=C sort | tr '\n' ' ')"
  expect "dirty: git status lists his four files and nothing else (lists: $changed)" \
    test "$changed" = "CLAUDE.md agents/helper.md my-notes.md settings.json "
}

check_after_update() {
  check_his_commits
  check_his_home
  check_his_edits
  check_links
  check_install
}
