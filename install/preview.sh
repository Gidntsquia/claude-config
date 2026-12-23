# shellcheck shell=bash
# `./install.sh --dry-run` (what an install would link, with nothing changed) and `./install.sh --uninstall` (the links
# into this clone taken out again). Sourced by install.sh.

# planned_links: every link an install with these choices makes, one "<source><TAB><target>" per line
planned_links() {
  local name folder file
  if agents_whole; then
    printf '%s\t%s\n' "$REPO/agents" "$CLAUDE_DIR/agents"
  else
    for name in $(repo_agents); do
      printf '%s\t%s\n' "$REPO/agents/$name.md" "$CLAUDE_DIR/agents/$name.md"
    done
    for folder in agents/report-writer agents/evals; do
      printf '%s\t%s\n' "$REPO/$folder" "$CLAUDE_DIR/$folder"
    done
  fi
  for name in $(repo_skills); do
    printf '%s\t%s\n' "$REPO/skills/$name" "$CLAUDE_DIR/skills/$name"
  done
  printf '%s\t%s\n' "$REPO/CLAUDE.md" "$CLAUDE_DIR/CLAUDE.md"
  [ "$STATUSLINE" = keep ] || printf '%s\t%s\n' "$REPO/statusline.sh" "$CLAUDE_DIR/statusline.sh"
  if [ "$OS" != windows ]; then
    printf '%s\t%s\n' "$REPO/bin/run-agent" "$HOME/.local/bin/run-agent"
    for folder in "$REPO"/hooks/*/; do
      folder="${folder%/}"
      printf '%s\t%s\n' "$folder" "$CLAUDE_DIR/hooks/${folder##*/}"
      [ ! -f "$folder/guard" ] || printf '%s\t%s\n' "$folder/guard" "$HOME/.local/bin/guard"
    done
    if [ "$TERMINAL" = true ]; then
      printf '%s\t%s\n' "$REPO/bin/tmux-quad" "$HOME/.local/bin/tmux-quad"
      printf '%s\t%s\n' "$REPO/terminal/tmux.conf" "$HOME/.tmux.conf"
    fi
  fi
  for folder in common $TOOLS_OS; do
    for file in $(tool_names "$folder"); do
      printf '%s\t%s\n' "$REPO/local-tools/$folder/$file" "$CLAUDE_DIR/local-tools/$file"
    done
  done
  [ "$OS" != wsl ] || printf '%s\t%s\n' "$REPO/wsl/CLAUDE.local.md" "$CLAUDE_DIR/CLAUDE.local.md"
}

# dry_run: one line per link an install would make, and one per step that is not a link. It writes nothing.
dry_run() {
  local source target new=0 there=0 yours=0
  echo "dry run: what ./install.sh would do in $CLAUDE_DIR ($OS); nothing is changed"
  while IFS=$'\t' read -r source target; do
    if replaceable "$target" "$source"; then
      there=$((there + 1))
    elif [ -e "$target" ] && [ ! -L "$target" ]; then
      echo "  yours stays: $target (the repo's is installed only as --agent-clash says)"
      yours=$((yours + 1))
    else
      echo "  would link $target -> $source"
      new=$((new + 1))
    fi
  done << EOF
$(planned_links)
EOF
  case "$SETTINGS" in
    replace) echo "  would write $CLAUDE_DIR/settings.json from the repo's (yours is deleted, no copy kept)" ;;
    merge) echo "  would add the keys you lack to $CLAUDE_DIR/settings.json (your values stay)" ;;
    keep) echo "  would leave $CLAUDE_DIR/settings.json as it is" ;;
  esac
  echo "  would save these choices in $CHOICES_FILE"
  [ "$OS" = windows ] || echo "  would register the run-agent MCP server and put ~/.local/bin on PATH when it is missing"
  if [ "$TERMINAL" = true ] && [ "$OS" != windows ]; then
    echo "  would set up the terminal: starship prompt and the \"Claude tmux\" profile"
  fi
  echo "dry run: $new to link, $there linked already, $yours of yours kept; nothing was changed"
}

# uninstall: remove every link into this clone (on Windows, every copy nobody edited) that an install made. Files of
# the user's own, settings.json and the saved choices stay.
uninstall() {
  local path removed=0
  for path in "$CLAUDE_DIR"/* "$CLAUDE_DIR"/skills/* "$CLAUDE_DIR"/agents/* "$CLAUDE_DIR"/hooks/* \
    "$CLAUDE_DIR"/local-tools/* "$HOME"/.local/bin/* "$HOME/.tmux.conf"; do
    in_clone "$path" || is_unedited_copy "$path" || continue
    rm -rf "${path:?}"
    echo "  removed $path"
    removed=$((removed + 1))
  done
  echo "uninstall: removed $removed links into $REPO"
  echo "  left as they are: $CLAUDE_DIR/settings.json, $CHOICES_FILE and every file of your own"
  [ "$OS" = windows ] || echo "  the run-agent MCP server stays registered; take it out with: claude mcp remove --scope user run-agent"
  echo "  to install again: ./install.sh"
}
