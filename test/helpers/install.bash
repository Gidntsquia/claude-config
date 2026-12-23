# The scratch homes of test/install.bats: story_install (helpers/stories.bash). Nothing here touches the real home: each
# home gets its own HOME, and what ignores HOME is stood in for.
FLAGS=(--no-terminal --statusline squid --settings merge)

# safe_home <folder>: make it the home (temp_home) and make it safe to run install.sh and claude in
safe_home() {
  temp_home "$1"
  mkdir -p "$HOME/.claude" "$HOME/.local/bin" "$HOME/.local/share" "$HOME/files"
  # claude keeps its program under ~/.local/share; its state, ~/.claude.json, it makes itself, as for a new user
  [ ! -d "$REAL_HOME/.local/share/claude" ] || ln -s "$REAL_HOME/.local/share/claude" "$HOME/.local/share/claude" || return 1
  export PATH="$HOME/.local/bin:$PATH"
  on_mac || return 0
  # macOS looks for keychains in $HOME/Library/Keychains. A home without one raises a "Keychain Not Found" dialog at
  # every claude run, and a link to the real folder would let a test read or overwrite the real login: each home gets
  # an empty keychain of its own. Never click "Reset To Defaults" in that dialog and never script it: it makes a new
  # login keychain and can cut you off from your saved passwords.
  mkdir -p "$HOME/Library/Keychains" && security create-keychain -p "" "$HOME/Library/Keychains/login.keychain-db" || return 1
  # `defaults` ignores HOME too and would read and write the real iTerm2 preferences: this one keeps files in the home
  cp "$FIX/install/defaults" "$HOME/.local/bin/defaults" && chmod +x "$HOME/.local/bin/defaults"
}
# the person's own keychain search list and default keychain, read only
real_keychains() { HOME="$REAL_HOME" security list-keychains -d user 2>&1 && HOME="$REAL_HOME" security default-keychain 2>&1; }

# quiet_claude: from here on `claude` in this home answers nothing and succeeds. The main home's first install and
# --check have used the real one; its `doctor` takes a second of both processors.
quiet_claude() {
  rm -f "$HOME/.local/bin/claude"
  printf '#!/bin/sh\nexit 0\n' > "$HOME/.local/bin/claude"
  chmod +x "$HOME/.local/bin/claude"
}

inst() { (cd "$K" && ./install.sh "$@"); }                                        # install.sh of the clone $K
broken_links() { find -L "$HOME/.claude" -maxdepth 2 -type l | grep -v /debug/; } # -L: a link that leads nowhere stays one
set_effort() { sed -i.old "s/^  \"effortLevel\": .*/  \"effortLevel\": \"$2\",/" "$1/settings.json" && rm "$1/settings.json.old"; }
release() { git -C "$ORIGIN" add -A && git_as -C "$ORIGIN" commit -qm "$1" && git -C "$ORIGIN" tag "$1"; }

# ---- UPDATING.md's own commands, read out of the page ---------------------------------------------------------------
# page_step <n>: the lines of step <n> under "## Steps"; command_in <n> <start>: its first `code span` starting so
page_step() {
  awk -v n="$1" '/^## /{ on = ($0 == "## Steps"); in_step = 0; next }
    on && /^[0-9]+\. /{ in_step = (index($0, n ". ") == 1) }
    on && in_step' "${PAGE:-$REPO/UPDATING.md}"
}
command_in() {
  local span
  span="$(page_step "$1" | grep -oE '`[^`]+`' | sed 's/^`//; s/`$//' | awk -v s="$2" 'index($0, s) == 1' | head -1)"
  [ -n "$span" ] || fail "UPDATING.md step $1 gives no command starting: $2" || return 1
  printf '%s\n' "$span"
}
# do_step <n> <start>: run step <n>'s command that starts so, as the page has it
do_step() {
  local command
  command="$(command_in "$1" "$2")" && eval "$command"
}
# update_as_documented: steps 3 to 8 (without gh) on the clone $K
update_as_documented() {
  local PAGE="$REPO/UPDATING.md" REPO="$K" TAG
  # shellcheck disable=SC2034  # the page's commands read it
  TAG="$(do_step 3 'git -C "$REPO" ls-remote')" || return 1
  do_step 4 'git -C "$REPO" fetch' || return 1
  do_step 5 'git -C "$REPO" stash push' || return 1
  do_step 6 'git -C "$REPO" merge --ff-only' || return 1
  if ! do_step 7 'git -C "$REPO" stash pop'; then
    do_step 7 'python3 "$REPO/bin/resolve-kept-edits.py"' && do_step 7 'git -C "$REPO" stash drop' || return 1
  fi
  (do_step 8 'cd "$REPO" && ./install.sh')
}

# ---- the two homes: each is made once; the tests read what each step printed (`saw <step>`) --------------------------
story_install() {
  ! on_mac || real_keychains > "$BATS_FILE_TMPDIR/keychains"
  origin && (main_story) && (used_home_story)
  ! on_mac || real_keychains > "$BATS_FILE_TMPDIR/keychains.after"
}
# origin: the repo as it is here, as a release both stories clone
origin() {
  temp_home "$BATS_FILE_TMPDIR/origin-home"
  ORIGIN="$BATS_FILE_TMPDIR/Gidntsquia/claude-config"
  copy_repo "$ORIGIN" && git -C "$ORIGIN" init -q && git -C "$ORIGIN" symbolic-ref HEAD refs/heads/main && release v9.0.0
}
# main_story: one home. A fresh install, --check, an update from an old layout by UPDATING.md, the clone moved twice,
# and --check over leftovers.
main_story() {
  local C
  safe_home "$BATS_FILE_TMPDIR/home" || return 1
  C="$HOME/.claude"
  K="$HOME/old place/claude-config"
  git clone -q "$ORIGIN" "$K" || return 1
  fresh_install
  update_from_old_layout
  move_the_clone "new place" moved
  rm -f "$C/claude-config.json" # the second move has no saved choices to read
  move_the_clone "third place" moved-again
  check_leftovers
}

fresh_install() {
  # shellcheck disable=SC2088  # install.sh opens the ~ itself
  step dry-run inst --dry-run --projects '~/files' "${FLAGS[@]}"
  step dry-run-left ls -A "$C"
  # shellcheck disable=SC2088  # install.sh opens the ~ itself
  step fresh inst --projects '~/files' "${FLAGS[@]}" --agent-clash replace
  step check inst --check
  step clone-status git -C "$K" status --porcelain
}

# update_from_old_layout: the layout of an install before v1.3 (whole folders linked), the user's own edits, a new release
update_from_old_layout() {
  local f
  rm -rf "$C/agents" "$C/hooks"
  for f in agents commands hooks; do ln -s "$K/$f" "$C/$f"; done
  ln -s "$K/skills/retired-skill" "$C/skills/retired-skill"
  mkdir -p "$ORIGIN/skills/zz-new-in-release"
  printf -- '---\nname: zz-new-in-release\ndescription: new in 9.1\n---\n' > "$ORIGIN/skills/zz-new-in-release/SKILL.md"
  set_effort "$ORIGIN" max
  release v9.1.0
  echo "beta only" > "$ORIGIN/BETA.txt"
  release v9.2.0-beta.1
  echo "my own rule" >> "$K/CLAUDE.md"
  echo "my own notes" > "$K/my-notes.txt"
  set_effort "$K" low # the line the release changes too, so the stash pop stops on a conflict
  cp "$C/claude-config.json" "$BATS_FILE_TMPDIR/choices.json"
  step update update_as_documented
  step update-status git -C "$K" status --porcelain
  step tag git -C "$K" describe --tags --exact-match
  step links find "$C" -maxdepth 1 -type l
  step choices diff "$BATS_FILE_TMPDIR/choices.json" "$C/claude-config.json"
  step stash git -C "$K" stash list
}

# move_the_clone <folder> <step>: there, and installed again
move_the_clone() {
  mkdir "$HOME/$1"
  mv "$K" "$HOME/$1/claude-config"
  K="$HOME/$1/claude-config"
  step "$2" inst
  step "$2-broken" broken_links
}

# check_leftovers: what --check has to name: leftovers of an older install, a tool of another system, a note of the user's
check_leftovers() {
  local f=macos/maclib.sh
  mkdir "$C/skills/old.pre-link"
  ! on_mac || f=wsl/winctl.ps1
  mkdir -p "$C/local-tools"
  ln -s "$K/local-tools/$f" "$C/local-tools/${f#*/}"
  printf 'kept from my old machine: %s\n' "/Us""ers/someone/notes" > "$K/my-kept-notes.md"
  quiet_claude
  step check-leftovers inst --check
  step uninstall inst --uninstall
  step uninstall-left find "$C" "$HOME/.local/bin" -maxdepth 2 -type l -lname '*claude-config*'
  step reinstall inst # the tests read this home afterwards: the links go back
}

# used_home_story: a second home, told it is Windows, where nothing can be linked and the user has files of their own.
used_home_story() {
  local C
  safe_home "$BATS_FILE_TMPDIR/used" || return 1
  export CLAUDE_CONFIG_INSTALL_OS=windows
  C="$HOME/.claude"
  K="$HOME/clone"
  git clone -q "$ORIGIN" "$K" || return 1
  printf '#!/bin/sh\necho "ln: Operation not permitted" >&2\nexit 1\n' > "$HOME/.local/bin/ln"
  chmod +x "$HOME/.local/bin/ln"
  quiet_claude
  mkdir -p "$C/skills/run-agent" "$HOME/my-mod"
  echo "my own run-agent" > "$C/skills/run-agent/SKILL.md"
  cp "$FIX/install/used-settings.json" "$C/settings.json"
  step used inst --projects "$HOME/files" --terminal --statusline squid --settings merge
  step used-settings cat "$C/settings.json"
  step used-check inst --check
  # an update of the repo reaches the copies on the next run; a copy the user edited stays theirs
  echo "updated line" | tee -a "$K/agents/planner.md" "$K/agents/worker.md" "$K/skills/review-skill/SKILL.md" > /dev/null
  echo "your line" >> "$C/agents/worker.md"
  step used-update inst
}
