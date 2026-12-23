#!/usr/bin/env bash
# Install this repo's Claude Code setup into ~/.claude. Your own files stay unless a flag says otherwise; no backup
# copy (.pre-link) is ever made, and nothing inside the clone is changed.
# Run ./install.sh --help for the flags; INSTALL.md is the guided version a Claude session follows.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
CLAUDE_DIR="$HOME/.claude"
CHOICES_FILE="$CLAUDE_DIR/claude-config.json"
# where versions before --default-profile kept the iTerm2 default profile
OLD_ITERM_FILE="$CLAUDE_DIR/claude-config.iterm-default.pre-link"

source "$REPO/install/platform.sh"
source "$REPO/install/links.sh"
source "$REPO/install/settings.sh"
source "$REPO/install/terminal.sh"
source "$REPO/install/check.sh"
source "$REPO/install/preview.sh"

usage() {
  cat << 'EOF'
usage: ./install.sh [flags]          (no flags: reuse the choices saved in ~/.claude/claude-config.json)
  --projects DIR                     folder where your projects live (default ~/files); tmux panes open there
  --terminal | --no-terminal         tmux 4 panes, tmux.conf, starship prompt, Windows Terminal / iTerm2 "Claude tmux"
                                     profile (default: no)
  --default-profile | --no-default-profile
                                     with --terminal: make that profile the one new terminal windows open with
  --statusline squid|plane|keep      the squid or plane status line, or keep yours (default: squid when you have none)
  --settings merge|keep|replace      settings.json: add only the keys you lack (default), leave it, or use the
                                     repo's (yours is deleted, no copy kept)
  --agent-clash keep|replace|skip    what to do when ~/.claude/agents or ~/.claude/skills already has one of this
                                     repo's names. Without the flag yours stays and the repo's is not installed
                                     (same as skip). keep: yours stays, repo copy added as <name>-claude-config.
                                     replace: yours is deleted (no copy kept) and the repo's is linked.
                                     Per name: planner=keep,worker=replace
  --check                            print one PASS/FAIL line per installed item; exit 1 on any FAIL
  --dry-run                          print what an install with these flags would link and write; nothing is changed
  --uninstall                        remove the links into this clone again; your own files, settings.json and the
                                     saved choices stay
  --help                             this text
Exit codes: 0 ok, 1 error or a FAIL in --check, 2 bad flag.
EOF
}

bad_value() {
  echo "install.sh: $*" >&2
  exit 2
}

bad_usage() {
  echo "install.sh: $*" >&2
  usage >&2
  exit 2
}

# read_flags <argument>...: set the choices the flags name; the others stay empty
read_flags() {
  PROJECTS="" TERMINAL="" DEFAULT_PROFILE="" STATUSLINE="" SETTINGS="" CLASH="" CHECK="" DRY_RUN="" UNINSTALL=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --projects | --statusline | --settings | --agent-clash)
        [ $# -ge 2 ] || bad_usage "$1 needs a value"
        set_value "$1" "$2"
        shift
        ;;
      --projects=* | --statusline=* | --settings=* | --agent-clash=*) set_value "${1%%=*}" "${1#*=}" ;;
      --terminal) TERMINAL=true ;;
      --no-terminal) TERMINAL=false ;;
      --default-profile) DEFAULT_PROFILE=true ;;
      --no-default-profile) DEFAULT_PROFILE=false ;;
      --check) CHECK=1 ;;
      --dry-run) DRY_RUN=1 ;;
      --uninstall) UNINSTALL=1 ;;
      -h | --help)
        usage
        exit 0
        ;;
      *) bad_usage "unknown flag $1" ;;
    esac
    shift
  done
}

set_value() {
  case "$1" in
    --projects) PROJECTS="$2" ;;
    --statusline) STATUSLINE="$2" ;;
    --settings) SETTINGS="$2" ;;
    --agent-clash) CLASH="$2" ;;
  esac
}

check_flag_values() {
  local item
  case "$STATUSLINE" in
    "" | squid | plane | keep) ;;
    *) bad_value "--statusline is squid, plane or keep" ;;
  esac
  case "$SETTINGS" in
    "" | merge | keep | replace) ;;
    *) bad_value "--settings is merge, keep or replace" ;;
  esac
  for item in ${CLASH//,/ }; do
    case "${item#?*=}" in
      keep | replace | skip) ;;
      *) bad_value "--agent-clash is keep, replace or skip, or <name>=<one of them>, joined by commas" ;;
    esac
  done
}

has_tmux_if_chosen() {
  [ "$TERMINAL" != true ] || [ "$OS" = windows ] || has_command tmux
}

say_tmux_is_missing() {
  echo "install.sh: tmux is missing (--terminal needs it). Install it with: $(how_to_get_tmux)" >&2
}

need_python() {
  find_python
  [ -z "$PYTHON" ] || return 0
  echo "install.sh: python3 is missing (the settings merge needs it). Install it with: $(how_to_get_python)" >&2
  has_tmux_if_chosen || say_tmux_is_missing
  echo "install.sh: nothing was changed; install what is listed and rerun" >&2
  exit 1
}

need_tmux() {
  ! has_tmux_if_chosen || return 0
  say_tmux_is_missing
  echo "install.sh: nothing was changed; install it and rerun, or pass --no-terminal" >&2
  exit 1
}

# saved <key>: that key's value in claude-config.json as it was when this run started (SAVED, read once)
saved() {
  local line
  while IFS= read -r line; do
    case "$line" in
      "$1="*)
        printf '%s\n' "${line#*=}"
        return
        ;;
    esac
  done <<< "$SAVED"
}

# default_choices: what is installed already says what was chosen when neither a flag nor the saved choices do
default_choices() {
  DEFAULT_TERMINAL=false
  ! was_ours "$HOME/.local/bin/tmux-quad" bin/tmux-quad || DEFAULT_TERMINAL=true
  DEFAULT_STATUSLINE=squid
  if was_ours "$CLAUDE_DIR/statusline.sh" statusline.sh; then
    ! grep -qs 'CLAUDE_STATUSLINE_THEME=plane' "$HOME/.bashrc" "$HOME/.zshrc" || DEFAULT_STATUSLINE=plane
  elif [ -f "$CLAUDE_DIR/settings.json" ] && config has "$CLAUDE_DIR/settings.json" statusLine; then
    DEFAULT_STATUSLINE=keep
  fi
  DEFAULT_SETTINGS=merge
  ! was_ours "$CLAUDE_DIR/settings.json" settings.json || DEFAULT_SETTINGS=replace
}

# choose <variable> <saved key> <default>: fill in a choice no flag made
choose() {
  local variable="$1" key="$2" value
  [ -z "${!variable}" ] || return 0
  value="$(saved "$key")"
  if [ -n "$value" ]; then
    REUSED+=" $key"
  fi
  printf -v "$variable" '%s' "${value:-$3}"
}

make_choices() {
  SAVED="" REUSED=""
  [ ! -f "$CHOICES_FILE" ] || SAVED="$(config saved "$CHOICES_FILE")"
  default_choices
  choose PROJECTS projects "$HOME/files"
  choose TERMINAL terminal "$DEFAULT_TERMINAL"
  choose DEFAULT_PROFILE defaultProfile false
  choose STATUSLINE statusline "$DEFAULT_STATUSLINE"
  choose SETTINGS settings "$DEFAULT_SETTINGS"
  choose CLASH agentClash ""
  PROJECTS="$(expand_tilde "$PROJECTS")"
  [ -z "$REUSED" ] || echo "reusing saved choices from $CHOICES_FILE:$REUSED"
}

# read_old_iterm_default: the iTerm2 default profile from before --default-profile
read_old_iterm_default() {
  ITERM_OLD="$(saved itermDefault)"
  if [ -z "$ITERM_OLD" ] && [ -f "$OLD_ITERM_FILE" ]; then
    ITERM_OLD="$(head -1 "$OLD_ITERM_FILE")"
  fi
}

# save_choices: so that a plain ./install.sh (or an update) makes them again
save_choices() {
  config save "$CHOICES_FILE" projects "$(native "$PROJECTS")" terminal "$TERMINAL" \
    defaultProfile "$DEFAULT_PROFILE" statusline "$STATUSLINE" settings "$SETTINGS" agentClash "$CLASH" \
    repo "$(native "$REPO")" version "$VERSION" itermDefault "$ITERM_OLD"
  rm -f "${OLD_ITERM_FILE:?}" # its value is in the choices now
  echo "  choices saved in $CHOICES_FILE"
}

install_all() {
  VERSION="$(sed -n 's/^version *= *"\(.*\)"/\1/p' "$REPO/pyproject.toml" | head -1)"
  echo "installing claude-config $VERSION from $REPO into $CLAUDE_DIR ($OS)"
  trap record_copies EXIT
  mkdir -p "$CLAUDE_DIR" "$PROJECTS"
  relink_moved
  make_own_folders
  read_old_iterm_default
  install_agents
  install_skills
  install_claude_md
  install_settings
  install_statusline
  [ "$OS" != mac ] || undo_old_iterm
  if [ "$OS" != windows ]; then
    install_commands
    put_on_path
    install_mcp_server
  fi
  install_terminal
  install_tools
  save_choices
  if [ "$OS" = windows ]; then
    echo "Skipped on Windows without WSL: tmux and terminal setup (https://github.com/Gidntsquia/claude-config/wiki/Setting-Up-WSL)"
  fi
  echo "done. Check it with: ./install.sh --check"
}

main() {
  detect_system
  read_flags "$@"
  check_flag_values
  need_python
  make_choices
  read_unedited_copies
  if [ -n "$CHECK" ]; then
    check_install
    return
  fi
  if [ -n "$DRY_RUN" ]; then
    dry_run
    return
  fi
  if [ -n "$UNINSTALL" ]; then
    uninstall
    return
  fi
  need_tmux
  install_all
}

main "$@"
