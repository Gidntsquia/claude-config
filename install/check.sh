# shellcheck shell=bash
# `./install.sh --check`: one PASS, FAIL, SKIP, WARN or NOTE line per installed item. Sourced by install.sh.

FAILS=0
pass() { echo "PASS $*"; }
skip() { echo "SKIP $*"; }
warn() { echo "WARN $*"; }
note() { echo "NOTE $*"; }
fail() {
  echo "FAIL $*"
  FAILS=$((FAILS + 1))
}

# is_installed <path> [repo path]: in_clone, and the link leads to something: a file an update renamed leaves a dead one
is_installed() { [ -e "$1" ] && in_clone "$@"; }

# check_link <path> <label> [repo path]: the path is a link into the clone or, on a Windows without links, a copy of
# [repo path]
check_link() {
  if is_installed "$1"; then
    pass "$2 -> $(resolve "$1")"
  elif [ -n "${3:-}" ] && is_installed "$1" "$3"; then
    pass "$2 (copy of $3)"
  elif [ -e "$1" ] && [ ! -L "$1" ]; then
    skip "$2: $1 is yours (kept; repo's not installed)"
  elif in_clone "$1"; then
    fail "$2: $1 is a link to a file that is gone (rerun install.sh)"
  else
    fail "$2: $1 is not a link into $REPO"
  fi
}

# check_item <agent|skill> <name> <its path under ~/.claude and in the repo> <path of the copy beside yours>
check_item() {
  if in_clone "$CLAUDE_DIR/$3" "$REPO/$3"; then
    pass "$1 $2"
  elif [ -e "$CLAUDE_DIR/$4" ]; then
    pass "$1 $2 (yours kept; repo copy is $2-claude-config)"
  elif [ -e "$CLAUDE_DIR/$3" ]; then
    skip "$1 $2 (yours kept, repo's skipped)"
  else
    fail "$1 $2: $CLAUDE_DIR/$3 missing"
  fi
}

check_clone() {
  local saved_repo
  saved_repo="$(saved repo)"
  if [ -f "$CHOICES_FILE" ] && { [ "$saved_repo" = "$(native "$REPO")" ] || [ "$saved_repo" = "$REPO" ]; }; then
    pass "$CHOICES_FILE names this clone ($REPO)"
  else
    fail "$CHOICES_FILE missing or names another clone (run ./install.sh)"
  fi
}

check_agents() {
  local name
  if agents_whole; then
    check_link "$CLAUDE_DIR/agents" "agents" "$REPO/agents"
    return
  fi
  for name in $(repo_agents); do
    check_item agent "$name" "agents/$name.md" "agents/$name-claude-config.md"
  done
}

# assistant_starts <path in assistant/>: the file is there, and the frontmatter starts it next to the real agent file
assistant_starts() {
  # shellcheck disable=SC2016 # the frontmatter's own words
  [ -f "$REPO/assistant/$1" ] && grep -qF '$(readlink -f \"$f\")\")/'"$1" "$REPO/assistant/assistant.md"
}

# check_assistant: the assistant agent lives in assistant/ (not agents/, so it is not installed for every folder); a
# project links its .claude/agents/assistant.md to it, and the frontmatter starts mcp/server.py and hooks/guard.py next
# to the real file
check_assistant() {
  local folder="$REPO/assistant"
  if [ -e "$CLAUDE_DIR/agents/assistant.md" ] || [ -L "$CLAUDE_DIR/agents/assistant.md" ]; then
    fail "assistant agent: $CLAUDE_DIR/agents/assistant.md exists, so it starts in every folder (remove it; the agent is linked into one project from $folder/assistant.md)"
  elif assistant_starts mcp/server.py && assistant_starts hooks/guard.py; then
    pass "assistant agent (agent file, MCP server and guard hook in $folder; starts only where a project links it)"
  else
    fail "assistant agent: the frontmatter of $folder/assistant.md does not resolve to $folder/mcp/server.py and $folder/hooks/guard.py"
  fi
}

check_skills() {
  local name
  for name in $(repo_skills); do
    check_item skill "$name" "skills/$name" "skills/$name-claude-config"
  done
}

check_claude_md() {
  if [ -L "$CLAUDE_DIR/CLAUDE.md" ] || [ ! -e "$CLAUDE_DIR/CLAUDE.md" ]; then
    check_link "$CLAUDE_DIR/CLAUDE.md" "CLAUDE.md" "$REPO/CLAUDE.md"
  else
    skip "CLAUDE.md is yours (add @$REPO/CLAUDE.md to it to use the repo's rules)"
  fi
}

# --- settings.json ---

# settings_have <line>: install/config.py found it in the installed settings.json (FOUND, its lines, is read once)
settings_have() {
  case $'\n'"$FOUND"$'\n' in
    *$'\n'"$1"$'\n'*) return 0 ;;
  esac
  return 1
}

check_settings() {
  if settings_have json; then
    pass "settings.json parses ($SETTINGS)"
  else
    fail "settings.json missing or not valid JSON (${FOUND#broken })"
  fi
  if [ "$SETTINGS" = keep ]; then
    skip "defer-artifact mod (settings.json kept; add $REPO/mods/defer-artifact to env.CLAUDE_CODE_PLUGIN_DIRS to load it)"
  elif settings_have mod; then
    pass "defer-artifact mod in env.CLAUDE_CODE_PLUGIN_DIRS ($REPO/mods/defer-artifact)"
  else
    fail "defer-artifact mod missing from env.CLAUDE_CODE_PLUGIN_DIRS in settings.json (rerun install.sh)"
  fi
  [ "$SETTINGS" = replace ] || return 0
  if [ -L "$CLAUDE_DIR/settings.json" ]; then
    fail "settings.json is still a link to the repo's (rerun install.sh: the installed copy must name $REPO in its run-agent rules)"
  elif settings_have generated; then
    pass "settings.json generated from the repo's (run-agent rules naming $REPO)"
  else
    skip "settings.json differs from the repo's (edited since install; rerun install.sh to regenerate)"
  fi
}

check_doctor() {
  if [ -z "$DOCTOR" ]; then
    fail "claude not on PATH (install: curl -fsSL https://claude.ai/install.sh | bash)"
  elif wait "$DOCTOR"; then
    pass "claude doctor"
  else
    fail "claude doctor exited non-zero"
  fi
}

check_statusline() {
  local lines
  if [ "$STATUSLINE" = keep ]; then
    skip "status line (kept yours)"
    return
  fi
  check_link "$CLAUDE_DIR/statusline.sh" "statusline.sh" "$REPO/statusline.sh"
  lines="$(bash "$CLAUDE_DIR/statusline.sh" --preview "$STATUSLINE" 2> /dev/null | wc -l | tr -d ' ')" || lines=0
  if [ "$lines" -gt 0 ]; then
    pass "statusline.sh --preview $STATUSLINE ($lines lines)"
  else
    fail "statusline.sh --preview $STATUSLINE printed nothing"
  fi
}

# check_personal_paths: tracked files fail; a file git does not track (yours, never pushed) is only listed
check_personal_paths() {
  local found untracked
  if found="$(bash "$REPO/scripts/find-personal-paths.sh" "$REPO")"; then
    pass "no personal paths in the clone's tracked files"
  else
    fail "personal paths in: $(echo "$found" | grep -v '^WARN ' | tr '\n' ' ')"
  fi
  untracked="$(echo "$found" | sed -n 's/^WARN //p' | tr '\n' ' ')"
  [ -z "$untracked" ] || warn "personal paths in untracked files (not pushed, so not a failure): $untracked"
}

# check_leftovers: a .pre-link backup of an older install.sh; as a skill or agent it still loads in every session
check_leftovers() {
  local path
  while IFS= read -r path; do
    case "$path" in
      "$CLAUDE_DIR"/projects/* | "$CLAUDE_DIR"/file-history/*) ;;
      *) warn "leftover from an older install, safe to delete: $path" ;;
    esac
  done < <(find "$CLAUDE_DIR" -maxdepth 3 -name '*.pre-link*' 2> /dev/null)
}

# --- run-agent ---

# check_allow_rules: every form run-agent is called in has a narrow allow rule, so auto mode never sends one to the
# classifier
check_allow_rules() {
  local rule have="" missing=""
  # shellcheck disable=SC2088 # the rules hold the ~ itself
  for rule in "~/.claude/skills/run-agent/scripts/run-agent.sh" "$REPO/skills/run-agent/scripts/run-agent.sh" \
    "bash ~/.claude/skills/run-agent/scripts/*" "bash $REPO/skills/run-agent/scripts/*" \
    "~/.local/bin/run-agent" "run-agent"; do
    case "$rule" in
      */\*) rule="Bash($rule)" ;;
      *) rule="Bash($rule *)" ;;
    esac
    have+="${have:+  }$rule"
    settings_have "rule $rule" || missing+="${missing:+ }$rule"
  done
  if [ -z "$missing" ]; then
    pass "run-agent allow rules (6): $have"
  else
    fail "run-agent allow rule missing: $missing (rerun install.sh)"
  fi
}

check_scheduled_runs() {
  local script="$REPO/skills/run-agent/scripts/run-agent.sh" line found
  # runs that failed or were skipped since a human last looked (run-agent jobs marks them seen)
  while IFS= read -r line; do
    [ -z "$line" ] || note "scheduled run $line"
  done < <(bash "$script" --failures)
  if found="$(bash "$script" --health 2>&1)"; then
    pass "scheduled /run-agent runs: $(grep -c '^ok' <<< "$found" || true) pending, every runner sleeping"
  else
    fail "a scheduled /run-agent run's runner is dead or errored: $(sed -n '/^FAIL/{p;q;}' <<< "$found") (cancel it or run run-agent.sh --revive)"
  fi
}

check_run_agent() {
  [ "$OS" != windows ] || return 0
  if is_installed "$HOME/.local/bin/run-agent"; then
    pass "run-agent shell command (~/.local/bin/run-agent)"
  else
    fail "run-agent shell command missing (rerun install.sh)"
  fi
  check_guard
  check_format_hook
  if [ "$SETTINGS" = keep ]; then
    skip "usage-guard hooks, /run-agent hook and run-agent allow rules (settings.json kept; copy them from $REPO/settings.json to use them)"
  else
    check_guard_hooks
    # a typed /run-agent runs through this hook with no model turn (zero tokens); the skill is the fallback
    if settings_have hook; then
      pass "/run-agent hook (UserPromptExpansion, matcher run-agent, timeout >= 60 s) in settings.json"
    else
      fail "/run-agent hook missing from settings.json (rerun install.sh with --settings merge or replace)"
    fi
    check_allow_rules
  fi
  if [ "$(mcp_state)" = ours ]; then
    pass "run-agent MCP server registered (user scope, $(mcp_server))"
  else
    fail "run-agent MCP server not registered in ~/.claude.json (run: $(mcp_add_command))"
  fi
  has_command uv || note "uv is not on PATH: the run-agent and assistant MCP servers start with uv (https://docs.astral.sh/uv/)"
  check_scheduled_runs
}

# --- the terminal setup ---

check_windows_terminal() {
  local file set_up=""
  while IFS= read -r file; do
    ! tmux_profile "$file" --check > /dev/null || set_up=1
  done < <(terminal_settings)
  if [ -n "$set_up" ]; then
    pass "Windows Terminal $WSL_DISTRO_NAME profile runs tmux-quad"
  else
    fail "Windows Terminal profile for $WSL_DISTRO_NAME does not run tmux-quad"
  fi
  if has_volume_task; then
    pass "Windows Terminal volume task"
  else
    fail "Windows Terminal volume task not registered"
  fi
}

check_terminal() {
  if [ "$TERMINAL" != true ] || [ "$OS" = windows ]; then
    skip "terminal setup (not chosen$([ "$OS" != windows ] || echo '; needs WSL'))"
    return
  fi
  if in_clone "$HOME/.local/bin/tmux-quad" && on_new_path "$HOME/.local/bin"; then
    pass "tmux-quad on PATH"
  else
    fail "tmux-quad not on PATH (open a new terminal, or add ~/.local/bin to PATH)"
  fi
  check_link "$HOME/.tmux.conf" "tmux.conf"
  if has_command tmux && tmux -L claude-config-check -f "$HOME/.tmux.conf" start-server \; kill-server; then
    pass "tmux loads ~/.tmux.conf"
  else
    fail "tmux missing or ~/.tmux.conf has errors"
  fi
  check_link "$HOME/.config/starship.toml" "starship.toml"
  if has_user_unit run-agent-revive.service; then
    pass "run-agent-revive.service enabled"
  elif in_rc 'run-agent.sh" --revive'; then
    pass "shell rc revives scheduled /run-agent runs"
  else
    fail "nothing revives scheduled /run-agent runs after a reboot (rerun install.sh)"
  fi
  case "$OS" in
    wsl) check_windows_terminal ;;
    mac)
      if [ -d /Applications/iTerm.app ]; then
        check_link "$ITERM_PROFILES/claude-tmux.json" "iTerm2 Claude tmux profile"
      else
        skip "iTerm2 not installed: no Claude tmux profile"
      fi
      ;;
  esac
}

# --- the evaluator tools ---

check_tools() {
  local folder name
  if [ "$OS" = wsl ]; then
    if [ -L "$CLAUDE_DIR/CLAUDE.local.md" ] || [ ! -e "$CLAUDE_DIR/CLAUDE.local.md" ]; then
      check_link "$CLAUDE_DIR/CLAUDE.local.md" "CLAUDE.local.md"
    else
      skip "CLAUDE.local.md is yours"
    fi
  fi
  for folder in common $TOOLS_OS; do
    for name in $(tool_names "$folder"); do
      check_link "$CLAUDE_DIR/local-tools/$name" "local-tools/$name ($folder)" "$REPO/local-tools/$folder/$name"
    done
  done
  for folder in wsl macos; do
    for name in $(tool_names "$folder"); do
      if ! is_tool_here "$name" && { [ -e "$CLAUDE_DIR/local-tools/$name" ] || [ -L "$CLAUDE_DIR/local-tools/$name" ]; }; then
        fail "local-tools/$name is a $folder tool; this install is ${TOOLS_OS:-neither wsl nor macos} (run ./install.sh)"
      fi
    done
  done
  [ "$OS" = mac ] || return 0
  if has_firefox_app; then
    pass "Firefox installed (the evaluator shows each item as a page in a Firefox of its own; phone pictures come from it)"
  else
    warn "Firefox not installed: items open in the default browser, no phone pictures"
  fi
}

# check_install: every line, and exit code 1 when one is a FAIL
check_install() {
  # claude doctor takes about a second: it runs beside the other checks, and its exit code is read at its own place
  DOCTOR=""
  if has_command claude; then
    claude doctor < /dev/null > /dev/null 2>&1 &
    DOCTOR=$!
  fi
  FOUND="$(config check "$CLAUDE_DIR/settings.json" "$REPO" "$(native "$REPO")" "$OS")"
  check_clone
  check_agents
  check_assistant
  check_skills
  check_claude_md
  check_settings
  check_doctor
  check_statusline
  check_personal_paths
  check_leftovers
  check_run_agent
  check_terminal
  check_tools
  if [ "$FAILS" -gt 0 ]; then
    echo "$FAILS check(s) failed"
    return 1
  fi
  echo "all checks passed"
}

# --- the usage guard ---
# Last in this file; links.sh says why.

check_guard() {
  if in_clone "$HOME/.local/bin/guard" && [ -f "$CLAUDE_DIR/hooks/usage-guard/usage_guard.py" ]; then
    pass "usage-guard (~/.claude/hooks/usage-guard, ~/.local/bin/guard)"
  else
    fail "usage-guard links missing (rerun install.sh)"
  fi
}

check_format_hook() {
  if in_clone "$CLAUDE_DIR/hooks/format-on-edit" "$REPO/hooks/format-on-edit"; then
    pass "format hook (~/.claude/hooks/format-on-edit)"
  else
    fail "format hook link missing (rerun install.sh)"
  fi
}

check_guard_hooks() {
  if grep -qs 'usage-guard/usage_guard.py' "$CLAUDE_DIR/settings.json"; then
    pass "usage-guard hooks in settings.json"
  else
    fail "usage-guard hooks missing from ~/.claude/settings.json (rerun install.sh)"
  fi
}
