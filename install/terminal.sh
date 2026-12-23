# shellcheck shell=bash
# The terminal setup of `--terminal`: tmux with 4 panes, the starship prompt, and the "Claude tmux" profile of
# Windows Terminal or iTerm2. Sourced by install.sh.

ITERM=com.googlecode.iterm2
ITERM_PROFILES="$HOME/Library/Application Support/iTerm2/DynamicProfiles"
FONT="JetBrainsMono Nerd Font"
VOLUME_TASK="Pin Windows Terminal Volume"

iterm_default() {
  defaults read "$ITERM" 'Default Bookmark Guid' 2> /dev/null || true
}

# undo_old_iterm: what older versions set (iTerm2 reading its whole preferences from this repo, and dynamic profiles
# that pointed at folders that exist on one machine only)
undo_old_iterm() {
  local folder file
  folder="$(defaults read "$ITERM" PrefsCustomFolder 2> /dev/null || true)"
  case "$folder" in
    "$REPO"* | */claude-config/iterm2*)
      defaults write "$ITERM" LoadPrefsFromCustomFolder -bool false || true
      defaults delete "$ITERM" PrefsCustomFolder || true
      echo "  iTerm2: stopped loading preferences from $folder (restart iTerm2)"
      ;;
  esac
  for file in "$ITERM_PROFILES"/*.json; do
    if [ -L "$file" ] && [ ! -e "$file" ]; then
      rm "${file:?}"
      echo "  iTerm2: removed broken profile link $(basename "$file")"
    fi
  done
  # in two pieces so that scripts/find-personal-paths.sh does not find the name here
  if [ "$(iterm_default)" = "september""-trip-tmux-autostart" ] && defaults delete "$ITERM" 'Default Bookmark Guid'; then
    echo "  iTerm2: default profile reset to iTerm2's own"
  fi
}

# has_user_unit <unit>: systemd starts it for this user at boot
has_user_unit() {
  systemctl --user is-enabled "$1" > /dev/null 2>&1
}

# enable_user_unit <unit file>: link it, and have systemd start it at boot. A user manager that will not (CI runners,
# containers) does not stop the install: a caller that needs the unit asks has_user_unit.
enable_user_unit() {
  local unit="${1##*/}" error
  mkdir -p "$HOME/.config/systemd/user"
  link "$1" "$HOME/.config/systemd/user/$unit"
  has_user_unit "$unit" && return
  if ! error="$(systemctl --user daemon-reload 2>&1 && systemctl --user enable "$unit" 2>&1)"; then
    echo "  systemd did not enable $unit${error:+: $error}"
  fi
}

in_rc() {
  grep -qsF -e "$1" "$(shell_rc)"
}

add_to_rc() {
  printf '%s\n' "$@" >> "$(shell_rc)"
}

# on_new_path <folder>: a new terminal has it on PATH. A Mac is asked by its files alone: a Claude started by its full
# path hands the installer a PATH that new terminals do not have.
on_new_path() {
  local file words=(-e "${1#"$HOME/"}")
  if [ "$OS" != mac ]; then
    case ":$STARTED_PATH:" in *":$1:"*) return 0 ;; esac
    in_rc "${1#"$HOME/"}"
    return
  fi
  # `brew shellenv` puts Homebrew's folder there without naming it as one; a commented-out line does nothing
  [ "$1" != /opt/homebrew/bin ] || words+=(-e 'brew shellenv')
  for file in "$HOME"/.zshrc "$HOME"/.zprofile "$HOME"/.zshenv /etc/paths /etc/paths.d/*; do
    [ -f "$file" ] || continue
    ! grep -v '^ *#' "$file" | grep -F "${words[@]}" > /dev/null || return 0
  done
  return 1
}

# put_on_path: new terminals find claude, uv, guard, run-agent and, with the terminal setup, a Mac's Homebrew tmux
put_on_path() {
  local folder
  if ! on_new_path "$HOME/.local/bin"; then
    # shellcheck disable=SC2016 # the rc file expands them
    add_to_rc "" 'export PATH="$HOME/.local/bin:$PATH"'
    echo "  added ~/.local/bin to PATH in $(shell_rc)"
  fi
  [ "$OS" = mac ] && [ "$TERMINAL" = true ] || return 0
  folder="$(dirname "$(command -v tmux)")"
  if ! on_new_path "$folder"; then
    add_to_rc "export PATH=\"\$PATH:$folder\""
    echo "  added $folder to PATH in $(shell_rc)"
  fi
}

# revive_scheduled_runs: a reboot or WSL restart kills the runners of scheduled /run-agent runs. A systemd user service
# restarts them at boot, silently (overdue runs are skipped); without one the shell rc does it.
revive_scheduled_runs() {
  if systemctl --user show-environment > /dev/null 2>&1; then
    enable_user_unit "$REPO/skills/run-agent/run-agent-revive.service"
  fi
  if ! has_user_unit run-agent-revive.service && ! in_rc 'run-agent.sh" --revive'; then
    # shellcheck disable=SC2016 # the rc file expands $HOME
    add_to_rc '[ -x "$HOME/.claude/skills/run-agent/scripts/run-agent.sh" ] && "$HOME/.claude/skills/run-agent/scripts/run-agent.sh" --revive  # restart /run-agent runs a reboot stopped'
  fi
}

install_starship() {
  local shell_name=bash
  [ "$OS" != mac ] || shell_name=zsh
  if ! has_command starship && [ ! -x "$HOME/.local/bin/starship" ]; then
    curl -fsS "https://starship.rs/install.sh" | sh -s -- -y -b "$HOME/.local/bin" > /dev/null ||
      echo "  starship install failed; see https://starship.rs"
  fi
  link "$REPO/terminal/starship.toml" "$HOME/.config/starship.toml"
  in_rc "starship init $shell_name" || add_to_rc "" "eval \"\$(starship init $shell_name)\""
  in_rc CLAUDE_STATUSLINE_NF || add_to_rc 'export CLAUDE_STATUSLINE_NF=1'
}

# --- Windows Terminal ---

# windows_folder <LOCALAPPDATA|USERPROFILE>: its path in Windows' form
windows_folder() {
  cmd.exe /C "echo %$1%" 2> /dev/null | tr -d '\r'
}

# terminal_settings: the settings file of every Windows Terminal there is (stable, preview), one per line
terminal_settings() {
  compgen -G "$(wslpath "$(windows_folder LOCALAPPDATA)")/Packages/Microsoft.WindowsTerminal*/LocalState/settings.json"
}

# tmux_profile <settings file> <font> [--default] | <settings file> --check: give this distro's profile tmux-quad
tmux_profile() {
  local file="$1"
  shift
  "$PYTHON" "$REPO/wsl/wt-profile.py" "$file" "$WSL_DISTRO_NAME" "wsl.exe -d $WSL_DISTRO_NAME -- $HOME/.local/bin/tmux-quad" "$@"
}

has_volume_task() {
  schtasks.exe /query /tn "$VOLUME_TASK" > /dev/null 2>&1
}

# register_volume_task <the Windows home>: the caller asks has_volume_task how it went
register_volume_task() {
  powershell.exe -NoProfile -Command "
    \$a = New-ScheduledTaskAction -Execute conhost.exe -Argument '--headless powershell.exe -MTA -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File $1\\Scripts\\terminal-volume.ps1'
    \$s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit 0 -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew
    Register-ScheduledTask -TaskName '$VOLUME_TASK' -Action \$a -Settings \$s -Force | Out-Null" || true
}

# pin_volume: Windows Terminal resets to 100% in the volume mixer after reboots; set it to 18% each time WSL boots.
# The .ps1 is copied (Windows runs it from %USERPROFILE%\Scripts), so rerun install.sh after editing it.
pin_volume() {
  local home scripts
  home="$(windows_folder USERPROFILE)"
  scripts="$(wslpath "$home")/Scripts"
  mkdir -p "$scripts"
  cp "$REPO/wsl/terminal-volume.ps1" "$scripts/terminal-volume.ps1"
  has_volume_task || register_volume_task "$home"
  enable_user_unit "$REPO/wsl/terminal-volume.service"
  if has_volume_task; then
    echo "  Windows Terminal volume will be set to 18% each time WSL boots"
  else
    echo "  Windows did not register the task $VOLUME_TASK, so Windows Terminal's volume is not set at boot"
  fi
}

install_windows_terminal() {
  local options=("$FONT") file
  [ "$DEFAULT_PROFILE" != true ] || options+=(--default)
  while IFS= read -r file; do
    tmux_profile "$file" "${options[@]}" | sed 's/^/  /' || true
  done < <(terminal_settings)
  if ! compgen -G "/mnt/c/Windows/Fonts/JetBrainsMonoNerdFont-*" > /dev/null &&
    ! compgen -G "$(wslpath "$(windows_folder LOCALAPPDATA)")/Microsoft/Windows/Fonts/JetBrainsMonoNerdFont-*" > /dev/null; then
    echo "  Install $FONT on Windows (https://www.nerdfonts.com/font-downloads) or the prompt shows boxes"
  fi
  pin_volume
}

# --- iTerm2 ---

# make_iterm_default: the "Claude tmux" profile opens in new windows; ITERM_OLD keeps the one that did before
make_iterm_default() {
  local old
  old="$(iterm_default)"
  [ "$old" != claude-config-claude-tmux ] || return 0
  ITERM_OLD="${old:-$ITERM_OLD}"
  defaults write "$ITERM" 'Default Bookmark Guid' -string claude-config-claude-tmux
  echo "  iTerm2: \"Claude tmux\" is now the default profile (restart iTerm2). To undo:"
  if [ -n "$old" ]; then
    echo "      defaults write $ITERM 'Default Bookmark Guid' -string '$old'"
  else
    echo "      defaults delete $ITERM 'Default Bookmark Guid'"
  fi
}

# how_to_get_font: works without Homebrew, and for an account that may not write to Homebrew's folders
how_to_get_font() {
  # shellcheck disable=SC2016 # the shell it is pasted into expands $HOME
  echo 'mkdir -p "$HOME/Library/Fonts" && curl -fsSL "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.tar.xz" | tar -xJ -C "$HOME/Library/Fonts" "JetBrainsMonoNerdFontMono-*"'
}

install_iterm() {
  if [ ! -d /Applications/iTerm.app ]; then
    echo "  iTerm2 is not installed (/Applications/iTerm.app): skipped the Claude tmux profile. Run tmux-quad in any terminal."
    return
  fi
  mkdir -p "$ITERM_PROFILES"
  link "$REPO/iterm2/DynamicProfiles/claude-tmux.json" "$ITERM_PROFILES/claude-tmux.json"
  echo "  iTerm2: added the \"Claude tmux\" profile (Settings > Profiles); colors also in $REPO/iterm2/claude-colors.itermcolors"
  [ "$DEFAULT_PROFILE" != true ] || make_iterm_default
  if ! compgen -G "$HOME/Library/Fonts/JetBrainsMono*Nerd*" > /dev/null && ! compgen -G "/Library/Fonts/JetBrainsMono*Nerd*" > /dev/null; then
    echo "  Install the Nerd Font or the prompt shows boxes:"
    echo "      $(how_to_get_font)"
  fi
}

install_terminal() {
  if [ "$TERMINAL" != true ]; then
    echo "  terminal setup: not chosen"
    return
  fi
  if [ "$OS" = windows ]; then
    echo "  terminal setup: skipped (tmux needs WSL, see https://github.com/Gidntsquia/claude-config/wiki/Setting-Up-WSL)"
    return
  fi
  mkdir -p "$HOME/.config"
  link "$REPO/bin/tmux-quad" "$HOME/.local/bin/tmux-quad"
  link "$REPO/terminal/tmux.conf" "$HOME/.tmux.conf"
  install_starship
  revive_scheduled_runs
  echo "  terminal: tmux-quad (4 panes in $PROJECTS), tmux.conf, starship prompt"
  case "$OS" in
    wsl) install_windows_terminal ;;
    mac) install_iterm ;;
    *)
      if has_command fc-list && [ -z "$(fc-list | grep -i 'nerd font')" ]; then
        echo "  Install a Nerd Font (https://www.nerdfonts.com/font-downloads) or the prompt shows boxes"
      fi
      ;;
  esac
}
