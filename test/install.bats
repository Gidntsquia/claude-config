#!/usr/bin/env bats
# install.sh, run for real in two scratch homes that are built once (helpers/install.bash); every test reads what the
# steps of those two stories printed and left. Git Bash spells the temp folder another way than install.sh prints it, so
# a path is matched from the home on.
load helpers/common

setup_file() { story install; }
setup() {
  H="$STORY/home"
  C="$H/.claude"
  U="$STORY/used"
  K="$H/third place/claude-config"
}

# why: branch install.sh:main
@test "fresh install: install.sh exits 0 and install.sh --check passes" {
  saw fresh
  assert_success
  saw check
  assert_success
  no_line '^(FAIL|WARN)'
  assert_equal "${output##*$'\n'}" "all checks passed"
  saw clone-status
  assert_output ""
  # --dry-run before that install named the links and left ~/.claude empty; --uninstall at the end takes them out
  saw dry-run
  assert_success
  a_line '^  would link .*home/\.claude/skills/run-agent -> .*/skills/run-agent$'
  a_line 'nothing was changed$'
  saw dry-run-left
  assert_output ""
  saw uninstall
  assert_success
  a_line '^  removed .*home/\.claude/skills/run-agent$'
  saw uninstall-left
  assert_output ""
  [ -f "$C/settings.json" ] || fail "uninstall took settings.json"
}

# why: bug 5 (escape:5) a Keychain Not Found dialog that came from a throwaway home
@test "macOS: a scratch home has a keychain of its own and the person's keychains stay as they were" {
  on_mac || skip "only macOS has keychains"
  assert_file_exist "$H/Library/Keychains/login.keychain-db"
  assert_equal "$(cat "$STORY/keychains.after")" "$(cat "$STORY/keychains")"
}

# why: bug 1e (escape:1e) --check failed on untracked files the user kept
@test "--check fails on a tool of another system and names a leftover .pre-link folder and the user's own untracked notes" {
  saw check-leftovers
  assert_failure
  a_line '^FAIL local-tools/(maclib.sh|winctl.ps1) is a (macos|wsl) tool'
  a_line '^WARN leftover from an older install, safe to delete: .*home/\.claude/skills/old\.pre-link$'
  a_line '^WARN personal paths in untracked files.*my-kept-notes.md'
  assert_output --partial "1 check(s) failed"
}

# why: bug 1a (escape:1a) install.sh made links inside the clone on an install with whole-folder links
@test "updating a pre-v1.3 layout: hooks becomes a real folder of links and the clone keeps its own" {
  saw update
  assert_success
  a_line '^  removed .*commands'
  a_line '^  removed .*retired-skill'
  saw links
  no_line '/(hooks|commands)$'
  [ -d "$C/hooks" ] || fail "no hooks folder"
  saw update-status
  assert_output " M CLAUDE.md"$'\n'" M settings.json"$'\n'"?? my-notes.txt"
}

# why: branch UPDATING.md:Steps
@test "update: UPDATING.md's commands reach the latest release, keep the user's edits and choices and link what is new" {
  saw tag
  assert_output "v9.1.0"
  saw stash
  assert_output ""
  saw choices
  assert_output ""
  saw update
  a_line '^resolved settings.json' # both sides changed one value: the user's stays
  grep -q '"effortLevel": "low"' "$K/settings.json"
  grep -qx "my own rule" "$C/CLAUDE.md"
  assert_equal "$(cat "$K/my-notes.txt")" "my own notes"
  saw check-leftovers
  a_line '^PASS skill zz-new-in-release'
}

# why: bug 1c (escape:1c) a moved clone's broken links were counted as the user's own files
@test "moved clone, with or without claude-config.json: a plain rerun relinks everything to the new path" {
  local s was="old place"
  for s in moved moved-again; do
    saw "$s"
    assert_success
    a_line "^  relinked .*home/\.claude/skills/run-agent \(was .*/$was/claude-config/skills/run-agent, now missing\)\$"
    no_line 'clash|kept yours|you have your own'
    saw "$s-broken"
    assert_output ""
    was="new place"
  done
  saw moved-again
  a_line '^  status line: squid$'
  ! grep -qE 'old place|new place' "$C/settings.json" || fail "the settings name an old path"
  saw check-leftovers
  assert_output --partial "1 check(s) failed" # the tool of another system, and nothing else
}

# why: branch scripts/merge-settings.py:main
@test "existing settings: your model, status line, deny list, plugin folders and skill stay, the repo's are added" {
  saw used
  assert_success
  a_line "^  kept yours: .*used/\.claude/skills/run-agent \(repo's not installed\)\$"
  assert_equal "$(cat "$U/.claude/skills/run-agent/SKILL.md")" "my own run-agent"
  saw used-settings
  run python3 -c '
import json, sys
s = json.loads(sys.argv[1]); deny = s["permissions"]["deny"]; dirs = s["env"]["CLAUDE_CODE_PLUGIN_DIRS"]
print(s["model"], s["statusLine"]["command"], "Bash(my-deny *)" in deny, len(deny) > 1, "/my/mod" in dirs, "mods/defer-artifact" in dirs, len(s["hooks"]) > 3)' "$output"
  assert_output "my-model my-status True True True True True"
  # a hook entry an earlier release wrote gives its place to the repo's wider one; the user's own entries stay
  hook='[{"type": "command", "command": "guard"}]'
  echo "{\"hooks\": {\"PostToolUse\": [{\"matcher\": \"Bash|Monitor\", \"hooks\": $hook}, {\"matcher\": \"Mine\", \"hooks\": $hook}]}}" > "$BATS_TEST_TMPDIR/user.json"
  echo "{\"hooks\": {\"PostToolUse\": [{\"matcher\": \"Bash|Monitor|Edit\", \"hooks\": $hook}]}}" > "$BATS_TEST_TMPDIR/repo.json"
  python3 "$REPO/scripts/merge-settings.py" "$BATS_TEST_TMPDIR/repo.json" "$BATS_TEST_TMPDIR/user.json" "$BATS_TEST_TMPDIR/out.json"
  run python3 -c 'import json, sys; print([e["matcher"] for e in json.load(open(sys.argv[1]))["hooks"]["PostToolUse"]])' "$BATS_TEST_TMPDIR/out.json"
  assert_output "['Bash|Monitor|Edit', 'Mine']"
}

# why: branch install.sh:link
@test "windows: what cannot be linked is copied, --check accepts the copies and says what is skipped without WSL" {
  saw used
  a_line 'this Windows account cannot make symlinks'
  a_line '^Skipped on Windows without WSL: tmux and terminal setup'
  [ ! -L "$U/.claude/agents/evaluator.md" ] # alone on its line: bats ignores a failure left of &&
  cmp "$U/.claude/agents/evaluator.md" "$REPO/agents/evaluator.md"
  cmp "$U/.claude/statusline.sh" "$REPO/statusline.sh"
  saw used-check
  assert_success
  a_line '^PASS skill review-skill'
}

# why: bug windows-stale-copy (escape:windows-stale-copy) a rerun after an update kept the old copies
@test "windows: a rerun after an update refreshes unedited copies and keeps edited ones" {
  saw used-update
  assert_success
  cmp "$U/.claude/agents/planner.md" "$U/clone/agents/planner.md"
  cmp "$U/.claude/skills/review-skill/SKILL.md" "$U/clone/skills/review-skill/SKILL.md"
  grep -qx "your line" "$U/.claude/agents/worker.md"
}
