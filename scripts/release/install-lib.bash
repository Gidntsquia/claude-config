# shellcheck shell=bash
# What the release tools share: this clone's files, a throwaway home made safe for claude, and checks that count.
# Sourced by docker-image.sh, rehearsal.sh and install-dirty.bash.

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

# --- checks: one "ok" or "FAIL" line each ---

FAILS=0
ok() { echo "ok   $*"; }
bad() {
  echo "FAIL $*"
  FAILS=$((FAILS + 1))
}

# expect <what> <command>...: ok when the command succeeds
expect() {
  local what="$1"
  shift
  if "$@"; then
    ok "$what"
  else
    bad "$what"
  fi
}

one_line() { tr '\n' ' ' <<< "$*"; }
indented() { sed 's/^/     /'; }

# --- this clone's files ---

# copy_present_files <folder>: the clone's tracked and untracked files as they are now, not the git-ignored ones
copy_present_files() {
  (
    cd "$REPO" || exit 1
    git ls-files -z --cached --others --exclude-standard |
      while IFS= read -r -d '' file; do
        [ ! -e "$file" ] || printf '%s\0' "$file"
      done |
      tar --null -T - -cf -
  ) | tar -xf - -C "$1"
}

# remove_deleted_files <clone of this clone>: the files that are committed but deleted here
remove_deleted_files() {
  git -C "$REPO" ls-files -z --deleted | (cd "$1" && xargs -0 rm -f --)
}

# clone_as_it_is <folder>: a clone at this clone's HEAD, with the files as they are here now
clone_as_it_is() {
  git clone -q "$REPO" "$1" &&
    git -C "$1" checkout -q "$(git -C "$REPO" rev-parse HEAD)" &&
    remove_deleted_files "$1" &&
    copy_present_files "$1"
}

# --- a throwaway home ---

# new_keychain <home>: macOS looks for keychains in $HOME/Library/Keychains, and a home with no login keychain there
# raises a "Keychain Not Found" dialog on every claude run. A link to the real folder stops the dialog but breaks
# isolation: the test claude could read, refresh or overwrite the real Claude Code login. So each throwaway home gets
# its own empty keychain, which goes when the home is removed. Never click "Reset To Defaults" in that dialog and
# never script it: it makes a new login keychain and can cut you off from your saved passwords.
new_keychain() {
  mkdir -p "$1/Library/Keychains" &&
    HOME="$1" security create-keychain -p "" "$1/Library/Keychains/login.keychain-db"
}

# set_up_home <home> <real home>: what the home gets before install.sh or claude runs in it. Returns 1, after one FAIL
# line, when it cannot be made safe to run claude in.
set_up_home() {
  local home="$1" real_home="$2" error
  mkdir -p "$home/.claude" "$home/.local/bin"
  # claude keeps its install under ~/.local; let the throwaway home see it
  if [ -d "$real_home/.local/share/claude" ]; then
    mkdir -p "$home/.local/share"
    ln -s "$real_home/.local/share/claude" "$home/.local/share/claude"
  fi
  [ ! -f "$real_home/.claude.json" ] || cp "$real_home/.claude.json" "$home/.claude.json"
  [ "$(uname -s)" = Darwin ] || return 0
  if ! error="$(new_keychain "$home" 2>&1)"; then
    bad "no throwaway keychain, so install.sh and claude were not run in this home: $(one_line "$error")"
    return 1
  fi
  # macOS `defaults` ignores HOME and would read and write the real iTerm2 preferences. This one keeps each key as a
  # file under the throwaway home.
  mkdir -p "$home/.fake-defaults"
  install -m 755 "$REPO/test/fixtures/install/defaults" "$home/.local/bin/defaults"
}
