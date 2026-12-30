#!/usr/bin/env bats
# stays bats in CI: a real iTerm2, as CI has run it; on your machine every test of it but one skips
# iTerm2 on a real Mac. All but the last change the account they run in, so they run on a CI runner only, where the
# workflow has put iTerm2 (get_iterm2 fetches it where it is missing).
#
# Error 1d with the real app. iTerm2 is open and reading its preferences from the clone
# while the update runs (a September install whose clone tracks the plist, then the steps UPDATING.md "Coming from
# an install before v1.3" gives). The update happens once, in three parts (`flow <part>`): each runs in the first test
# that reads what it recorded, after the parts before it.

load helpers/common

ci_mac() {
  on_mac || return 1
  [ "${GITHUB_ACTIONS:-}" = true ] || [ "${ITERM2_LIVE:-}" = 1 ]
}

SEP_COMMIT=faaebbb # the last commit that tracks the plist
PLIST=iterm2/com.googlecode.iterm2.plist
DOM=com.googlecode.iterm2

# went_well <step>...: these commands of the update run succeeded
went_well() {
  local name
  for name in "$@"; do
    saw "$name" && assert_success || return 1
  done
}
# flow start|install|check: the update up to and with this part, each part once
flow() {
  local part
  if ! ci_mac; then skip "changes the account's real iTerm2 preferences: a CI Mac only (ITERM2_LIVE=1 to run anyway)"; fi
  F="$BATS_FILE_TMPDIR/flow"
  mkdir -p "$F"
  temp_home
  export HOME="$REAL_HOME" # this one works in the account's own home
  K="$REAL_HOME/files/claude-config-iterm2-live"
  C="$REAL_HOME/.claude"
  B="$C/iterm2-prefs-backup"
  DP="$REAL_HOME/Library/Application Support/iTerm2/DynamicProfiles/claude-tmux.json"
  for part in start install check; do
    if mkdir "$F/$part" 2> /dev/null; then "update_$part"; fi # else an earlier test ran it
    [ "$part" != "$1" ] || return 0
  done
}

in_clone() { (cd "$K" && /bin/bash "$REPO/test/helpers/stock-mac.sh" ./install.sh "$@"); }
clone_september() { git clone -q "$REPO" "$K" && git -C "$K" checkout -q -B main "$SEP_COMMIT"; }
tracks_plist() { [ -n "$(git -C "$K" ls-files "$PLIST")" ]; }
loads_from_clone() { [ "$(defaults read "$DOM" PrefsCustomFolder 2> /dev/null)" = "$K/iterm2" ]; }
sees_change() { [ -n "$(git -C "$K" status --porcelain -- iterm2)" ]; }
merge_head() { git -C "$K" merge --ff-only "$1" && [ ! -e "$K/$PLIST" ]; }
profile_linked() { [ -f "$DP" ] && [ "$DP" -ef "$K/iterm2/DynamicProfiles/claude-tmux.json" ]; }
profile_named() {
  local n
  n="$(plutil -extract Profiles.0.Name raw -o - "$DP" 2>&1)"
  echo "Profiles.0.Name: $n"
  [ "$n" = "Claude tmux" ]
}
not_from_clone() { ! defaults read "$DOM" PrefsCustomFolder > /dev/null 2>&1 && [ "$(defaults read "$DOM" LoadPrefsFromCustomFolder)" = 0 ]; }
started_or_refused() { pgrep -x iTerm2 || [ -e "$F/open.refused" ]; }
process_gone() { ! kill -0 "$1" 2> /dev/null; }

# update_start: iTerm2 open on the September clone's plist, then UPDATING.md "Coming from an install before v1.3", steps
# 1 to 3, with iTerm2 open the whole time
update_start() {
  get_iterm2
  september_install || return 0
  open_iterm2
  step reads_clone loads_from_clone
  printf 'what iTerm2 saved while open\n' >> "$K/$PLIST"
  cp "$K/$PLIST" "$F/plist.orig" # iTerm2 rewrites its file
  step dirty sees_change
  mkdir -p "$B" && cp -p "$K/$PLIST" "$B/"                  # 1
  git -C "$K" restore iterm2/                               # 2
  step pulled merge_head "$(git -C "$REPO" rev-parse HEAD)" # 3
}

# update_install: step 4 of the page, and what it left
update_install() {
  [ -e "$K/$PLIST" ] || cp -p "$B/$(basename "$PLIST")" "$K/$PLIST"
  step install in_clone --projects "$(printf '\176/files')" --terminal --statusline squid --settings replace # 4
  step still_running pgrep -x iTerm2
  step plist_there test -f "$K/$PLIST"
  step plist_same cmp "$K/$PLIST" "$F/plist.orig"
  step said_added grep 'iTerm2: added the "Claude tmux" profile' "$BATS_FILE_TMPDIR/step.install"
  step linked profile_linked
  step named profile_named
  step converts plutil -convert xml1 -o /dev/null "$DP"
  step unloaded not_from_clone
}

update_check() {
  step check in_clone --check
  step check_line grep '^PASS.*iTerm2 Claude tmux profile' "$BATS_FILE_TMPDIR/step.check"
}

get_iterm2() {
  local brew
  if [ ! -d /Applications/iTerm.app ]; then
    brew="$(command -v brew || echo /opt/homebrew/bin/brew)"
    "$brew" install --cask iterm2 > "$F/brew.log" 2>&1 || tail -3 "$F/brew.log"
  fi
  step installed test -d /Applications/iTerm.app
}

# september_install: the clone at the commit that tracks the plist, the whole-folder links, iTerm2 told to load
# and save its preferences in the clone
september_install() {
  local f
  rm -rf "$K"
  mkdir -p "$REAL_HOME/files" "$C"
  step clone clone_september
  [ "$(cat "$BATS_FILE_TMPDIR/step.clone.rc")" = 0 ] || return 1
  step tracks tracks_plist
  for f in agents commands hooks CLAUDE.md settings.json statusline.sh; do
    if [ -e "$K/$f" ] && [ ! -e "$C/$f" ]; then ln -s "$K/$f" "$C/$f"; fi
  done
  defaults write "$DOM" PrefsCustomFolder -string "$K/iterm2"
  defaults write "$DOM" LoadPrefsFromCustomFolder -bool true
}

open_iterm2() {
  local op
  xattr -dr com.apple.quarantine /Applications/iTerm.app 2> /dev/null || true
  # `open` runs in the background and is killed if it has not returned, so it cannot hold the job
  echo "# iterm2: open -g -a iTerm" >&3
  : > "$F/launched"
  without_bats_fds sh -c 'open -g -a iTerm || : > "$1"' _ "$F/open.refused" < /dev/null > "$F/open.log" 2>&1 &
  op=$!
  wait_until 20 started_or_refused || true
  if ! pgrep -x iTerm2; then
    # a runner's login session may not let `open` start an app; the app's own program is the same iTerm2
    echo "# iterm2: open did not start it ($(head -3 "$F/open.log" | tr '\n' ' ')); starting the app's program itself" >&3
    without_bats_fds nohup /Applications/iTerm.app/Contents/MacOS/iTerm2 < /dev/null > "$F/app.log" 2>&1 &
    wait_until 40 pgrep -x iTerm2 || head -5 "$F/app.log"
  fi
  wait_until 20 process_gone "$op" || kill "$op" 2> /dev/null || true
  step running pgrep -x iTerm2
  # it has started far enough to have made its own folder
  wait_until 30 test -d "$REAL_HOME/Library/Application Support/iTerm2" || true
}

teardown_file() {
  if [ -f "$BATS_FILE_TMPDIR/flow/launched" ]; then pkill -x iTerm2 || true; fi
}

# why: bug 1d (escape:1d) a pull would have taken away iTerm2's preferences
@test "macOS: the update starts as it did on the real Mac: iTerm2 running on the clone's plist, its own write a local change, the pull deleting it" {
  flow start
  went_well installed clone tracks running reads_clone dirty pulled
}

# why: bug 1d (escape:1d) a pull would have taken away iTerm2's preferences
@test "macOS: install.sh under bash 3.2 and the stock PATH succeeds during the update and iTerm2 stays running" {
  flow install
  went_well install still_running
}

# why: bug 1d (escape:1d) a pull would have taken away iTerm2's preferences
@test "macOS: an update run while the real iTerm2 reads its preferences from the clone keeps its plist, byte for byte" {
  flow install
  went_well plist_there plist_same
}

# why: bug 1d (escape:1d) a pull would have taken away iTerm2's preferences
@test "macOS: the Claude tmux profile is added as a file iTerm2 can read, linked into the clone, and iTerm2 no longer loads its preferences from the clone" {
  flow install
  went_well said_added linked named converts unloaded
}

# why: bug 1d (escape:1d) a pull would have taken away iTerm2's preferences
@test "macOS: install.sh --check after the update ends all checks passed and passes the iTerm2 profile" {
  flow check
  went_well check
  assert_equal "$(tail -n 1 "$BATS_FILE_TMPDIR/step.check")" "all checks passed"
  went_well check_line
}

# why: branch install.sh:--default-profile
# bats test_tags=slow
@test "macOS: making the Claude profile iTerm2's default remembers which profile was your default" {
  on_mac || skip "iTerm2 is a Mac app"
  [ -d /Applications/iTerm.app ] || skip "install.sh sets the default profile only where /Applications/iTerm.app exists"
  temp_home
  unset CLAUDE_CONFIG_DIR CLAUDE_CODE_PLUGIN_DIRS CLAUDE_CONFIG_INSTALL_OS
  # the PATH of a new account: neither ~/.local/bin nor Homebrew's folder, where tmux is, and a .zshrc that names the
  # first in a comment only. Stand-ins: `defaults` (the real one ignores HOME), a starship so that nothing is
  # downloaded, and a claude: the real one, run in a home without a keychain, opens a dialog.
  local name bin="$BATS_TEST_TMPDIR/bin" tmux_folder
  tmux_folder="$(dirname "$(command -v tmux)")"
  mkdir -p "$bin" "$TEST_HOME/.local/bin"
  cp "$FIX/install/defaults" "$bin/defaults"
  chmod +x "$bin/defaults"
  for name in starship claude; do ln -s "$FIX/stand-ins/exit-0" "$TEST_HOME/.local/bin/$name"; done
  echo '# export PATH=$HOME/.local/bin:$PATH' > "$TEST_HOME/.zshrc"
  PATH="$bin:/usr/bin:/bin:/usr/sbin:/sbin"
  [ "$(command -v defaults)" = "$bin/defaults" ] || fail "the stand-in is not first on PATH"
  defaults write com.googlecode.iterm2 'Default Bookmark Guid' -string my-own-profile
  run bash "$REPO/install.sh" --projects "$TEST_HOME/files" --terminal --default-profile
  assert_success
  run env HOME="$TEST_HOME" /bin/zsh -lc '. "$HOME/.zshrc" 2> /dev/null; command -v tmux tmux-quad'
  assert_output "$tmux_folder/tmux"$'\n'"$TEST_HOME/.local/bin/tmux-quad"
  assert_equal "$(defaults read com.googlecode.iterm2 'Default Bookmark Guid')" claude-config-claude-tmux
  run python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("itermDefault"))' "$TEST_HOME/.claude/claude-config.json"
  assert_output my-own-profile
}
