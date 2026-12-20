# shellcheck shell=bash
# What Claude Code reads at its start: settings.json, the status line and run-agent's MCP server. Sourced by install.sh.

STATUSLINE_SETTING='"statusLine": {"type": "command", "command": "bash ~/.claude/statusline.sh"}'

# settings_rules <file>: the run-agent allow rules of <file>, a copy of the repo's settings, name this clone, and its
# mods are among the plugin folders, after the ones in the installed settings.json and in the shell's
# CLAUDE_CODE_PLUGIN_DIRS
settings_rules() {
  config settings "$1" "$CLAUDE_DIR/settings.json" "$REPO" "$(native "$REPO")" "$OS"
}

# put_settings <new file>: make it ~/.claude/settings.json. An older install made that a link into the clone.
put_settings() {
  [ ! -L "$CLAUDE_DIR/settings.json" ] || rm "${CLAUDE_DIR:?}/settings.json"
  mv "$1" "$CLAUDE_DIR/settings.json"
}

# replace_settings: a generated copy, not a link: the installed file names this clone's path, which the committed one
# must not carry
replace_settings() {
  cp "$REPO/settings.json" "$1"
  settings_rules "$1"
  put_settings "$1"
  echo "  settings.json: generated from the repo's, run-agent allow rules naming $REPO (rerun install.sh after editing the repo's)"
}

# merge_settings: your values win, statusLine included
merge_settings() {
  local options=()
  [ "$STATUSLINE" != keep ] || options=(--drop-key statusLine)
  "$PYTHON" "$REPO/scripts/merge-settings.py" "$REPO/settings.json" "$CLAUDE_DIR/settings.json" "$1" \
    ${options[@]+"${options[@]}"} | sed 's/^/  /'
  settings_rules "$1"
  if [ "$STATUSLINE" != keep ] && ! grep -qs 'statusline.sh' "$1"; then
    echo "  your settings.json has its own statusLine, which the merge keeps. To use this repo's, set it to:"
    echo "      $STATUSLINE_SETTING"
  fi
  put_settings "$1"
}

install_settings() {
  local new="$CLAUDE_DIR/.settings.new.$$"
  case "$SETTINGS" in
    replace) replace_settings "$new" ;;
    merge) merge_settings "$new" ;;
    keep)
      echo "  settings.json: left as it is"
      if [ "$STATUSLINE" != keep ] && ! grep -qs 'statusline.sh' "$CLAUDE_DIR/settings.json"; then
        echo "  to see the status line, add to settings.json: $STATUSLINE_SETTING"
      fi
      ;;
  esac
}

# remove_from_rc <line>: written through the file, which may be a link into the user's own dotfiles
remove_from_rc() {
  local rc rest
  rc="$(shell_rc)"
  rest="$(awk -v line="$1" '$0 != line' "$rc")"
  printf '%s' "${rest:+$rest$'\n'}" > "$rc"
}

install_statusline() {
  local theme='export CLAUDE_STATUSLINE_THEME=plane'
  if [ "$STATUSLINE" = keep ]; then
    echo "  status line: kept yours"
    return
  fi
  link "$REPO/statusline.sh" "$CLAUDE_DIR/statusline.sh"
  if [ "$STATUSLINE" = plane ]; then
    grep -qsx "$theme" "$(shell_rc)" || echo "$theme" >> "$(shell_rc)"
    echo "  status line: plane (open a new terminal, or run: $theme)"
  else
    if grep -qsx "$theme" "$(shell_rc)"; then
      remove_from_rc "$theme"
    fi
    echo "  status line: squid"
  fi
  if [ "$OS" = windows ] && ! has_command jq; then
    echo "  the status line needs jq, which is not on PATH (install: winget install jqlang.jq)"
  fi
}

# --- run-agent's MCP server ---
# Agents hand off through its tools, so the auto-mode classifier never reads a handoff. It is registered for every
# session at user scope.

# mcp_server: its path, the installed one when that is a link into this clone
mcp_server() {
  if in_clone "$CLAUDE_DIR/skills/run-agent" "$REPO/skills/run-agent"; then
    echo "$CLAUDE_DIR/skills/run-agent/mcp/server.py"
  else
    echo "$REPO/skills/run-agent/mcp/server.py"
  fi
}

mcp_add_command() {
  echo "claude mcp add --transport stdio --scope user run-agent -- $(mcp_server)"
}

# mcp_state: ours, other (a server of another clone) or none
mcp_state() {
  config mcp "$HOME/.claude.json" "$REPO/skills/run-agent/mcp/server.py"
}

install_mcp_server() {
  local state error
  if ! has_command claude; then
    echo "  run-agent MCP server: claude is not on PATH. After installing Claude Code, run:"
    echo "      $(mcp_add_command)"
    return
  fi
  state="$(mcp_state)"
  if [ "$state" = ours ]; then
    echo "  run-agent MCP server: already registered"
    return
  fi
  if [ "$state" = other ]; then
    claude mcp remove --scope user run-agent > /dev/null || true
  fi
  if error="$(claude mcp add --transport stdio --scope user run-agent -- "$(mcp_server)" 2>&1)"; then
    echo "  run-agent MCP server: registered (user scope, $(mcp_server))"
  else
    echo "  run-agent MCP server: not registered (claude mcp add failed${error:+: $error}). Run: $(mcp_add_command)"
  fi
}
