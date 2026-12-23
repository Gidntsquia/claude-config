# shellcheck shell=bash
# The system install.sh runs on, and what differs between systems. Sourced by install.sh.

# shellcheck disable=SC2034 # install.sh reads TOOLS_OS
# detect_system: set OS (linux, wsl, mac or windows) and TOOLS_OS (its folder under local-tools/, or nothing)
detect_system() {
  OS=linux
  case "$(uname -s)" in
    Darwin) OS=mac ;;
    MINGW* | MSYS* | CYGWIN*) OS=windows ;;
    *)
      # A Docker container on a WSL host shares its kernel (microsoft in /proc/version) but is not WSL.
      if grep -qi microsoft /proc/version 2> /dev/null && [ -n "${WSL_DISTRO_NAME:-}" ] && has_command wslpath; then
        OS=wsl
      fi
      ;;
  esac
  OS="${CLAUDE_CONFIG_INSTALL_OS:-$OS}" # tests only: pretend to be another system
  case "$OS" in
    wsl) TOOLS_OS=wsl ;;
    mac) TOOLS_OS=macos ;;
    *) TOOLS_OS="" ;;
  esac
  # A new account's shell knows neither folder: claude, uv and this repo's commands are in the first, and on a Mac
  # Homebrew's programs in the others, put there by another account maybe. put_on_path adds them to new terminals.
  STARTED_PATH="$PATH"
  PATH="$PATH:$HOME/.local/bin"
  [ "$OS" != mac ] || PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
  # Git Bash makes copies for ln -s unless told to make real Windows symlinks (needs Developer Mode or admin).
  if [ "$OS" = windows ]; then
    export MSYS=winsymlinks:nativestrict
  fi
  # Windows Python reads files as cp1252 by default; settings.json and the agents are UTF-8 (em dashes, emoji).
  export PYTHONUTF8=1
}

has_command() {
  command -v "$1" > /dev/null 2>&1
}

has_firefox_app() {
  [ -d "${CLAUDE_CONFIG_FIREFOX_APP:-/Applications/Firefox.app}" ]
}

# find_python: set PYTHON to a python that starts, or to nothing
find_python() {
  local name
  PYTHON=""
  for name in python3 python; do
    has_command "$name" || continue
    # A stock Mac has /usr/bin/python3 as a stub that opens an "install developer tools" window; do not start it.
    if [ "$(uname -s)" = Darwin ] && [ "$(command -v "$name")" = "/usr/bin/$name" ] && ! xcode-select -p > /dev/null 2>&1; then
      continue
    fi
    if "$name" -c 'import json' > /dev/null 2>&1; then
      PYTHON="$name"
      return
    fi
  done
}

how_to_get_python() {
  case "$OS" in
    mac) echo "xcode-select --install   (or: brew install python)" ;;
    windows) echo "winget install Python.Python.3.12" ;;
    *) echo "sudo apt-get install -y python3" ;;
  esac
}

how_to_get_tmux() {
  case "$OS" in
    mac) echo "brew install tmux   (Homebrew: https://brew.sh)" ;;
    *) echo "sudo apt-get install -y tmux" ;;
  esac
}

# shell_rc: the file an interactive shell of this system reads
shell_rc() {
  if [ "$OS" = mac ]; then
    echo "$HOME/.zshrc"
  else
    echo "$HOME/.bashrc"
  fi
}

# config <command> <argument>...: install/config.py, which does the work with JSON
config() {
  "$PYTHON" "$REPO/install/config.py" "$@"
}

# resolve <path>: where it really is. readlink -f keeps Git Bash's /c/... form (Windows python would print C:\...);
# old macOS lacks it, so python is the fallback.
resolve() {
  readlink -f "$1" 2> /dev/null || "$PYTHON" -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$1"
}

# native <path>: on Windows the C:/... form, which Windows programs (python, node) can open; elsewhere unchanged
native() {
  if [ "$OS" = windows ] && has_command cygpath; then
    cygpath -m "$1"
  else
    printf '%s\n' "$1"
  fi
}

expand_tilde() {
  case "$1" in
    \~) echo "$HOME" ;;
    \~/*) echo "$HOME/${1#\~/}" ;;
    *) echo "$1" ;;
  esac
}
