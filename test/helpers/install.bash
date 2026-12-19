# The scratch homes of test/install.bats. Nothing here touches the real home: each home gets its own HOME, and what
# ignores HOME is stood in for.
FLAGS=(--no-terminal --statusline squid --settings merge)

# safe_home <folder>: make it the home (temp_home) and make it safe to run install.sh and claude in
safe_home() {
  temp_home "$1"
  mkdir -p "$HOME/.claude" "$HOME/.local/bin" "$HOME/.local/share" "$HOME/files"
  # claude keeps its program under ~/.local/share and its state in ~/.claude.json
  [ ! -d "$REAL_HOME/.local/share/claude" ] || ln -s "$REAL_HOME/.local/share/claude" "$HOME/.local/share/claude" || return 1
  [ ! -f "$REAL_HOME/.claude.json" ] || cp "$REAL_HOME/.claude.json" "$HOME/.claude.json"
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

inst() { (cd "$K" && ./install.sh "$@"); }                # install.sh of the clone $K
broken_links() { find "$HOME/.claude" -maxdepth 2 -type l ! -exec test -e {} \; -print | grep -v /debug/; }
set_effort() { sed -i.old "s/^  \"effortLevel\": .*/  \"effortLevel\": \"$2\",/" "$1/settings.json" && rm "$1/settings.json.old"; }
release() { git -C "$ORIGIN" add -A && git_as -C "$ORIGIN" commit -qm "$1" && git -C "$ORIGIN" tag "$1"; }

# ---- UPDATING.md's own commands, read out of the page ---------------------------------------------------------------
# page_step <n>: the lines of step <n> under "## Steps"; command_in <n> <start>: its first `code span` starting so
page_step() {
  awk -v n="$1" '/^## /{ on = ($0 == "## Steps"); in_step = 0; next }
    on && /^[0-9]+\. /{ in_step = (index($0, n ". ") == 1) }
    on && in_step' "$REPO/UPDATING.md"
}
command_in() {
  local span
  span="$(page_step "$1" | grep -oE '`[^`]+`' | sed 's/^`//; s/`$//' | awk -v s="$2" 'index($0, s) == 1' | head -1)"
  [ -n "$span" ] || { echo "UPDATING.md step $1 gives no command starting: $2" >&2; return 1; }
  printf '%s\n' "$span"
}
# update_as_documented: steps 3 to 8 (without gh) on the clone $K
update_as_documented() {
  local find look keep move pop resolve drop relink TAG
  find="$(command_in 3 'git -C "$REPO" ls-remote')" && look="$(command_in 4 'git -C "$REPO" fetch')" &&
    keep="$(command_in 5 'git -C "$REPO" stash push')" && move="$(command_in 6 'git -C "$REPO" merge --ff-only')" &&
    pop="$(command_in 7 'git -C "$REPO" stash pop')" && resolve="$(command_in 7 'python3 "$REPO/bin/resolve-kept-edits.py"')" &&
    drop="$(command_in 7 'git -C "$REPO" stash drop')" && relink="$(command_in 8 'cd "$REPO" && ./install.sh')" || return 1
  local REPO="$K"
  TAG="$(eval "$find")" && eval "$look" && eval "$keep" && eval "$move" && { eval "$pop" || { eval "$resolve" && eval "$drop"; }; } &&
    ( eval "$relink" )
}

# ---- the two stories: each is run once, in setup_file; the tests read what each step printed (`saw <step>`) ---------
# main_story: one home. A fresh install, --check, --check over leftovers, an update from an old layout by UPDATING.md,
# and the clone moved twice.
main_story() {
  local f C N
  safe_home "$BATS_FILE_TMPDIR/home" || return 1
  C="$HOME/.claude"; ORIGIN="$BATS_FILE_TMPDIR/Gidntsquia/claude-config"; K="$HOME/old place/claude-config"
  copy_repo "$ORIGIN" && git -C "$ORIGIN" init -q && git -C "$ORIGIN" symbolic-ref HEAD refs/heads/main && release v9.0.0 &&
    git clone -q "$ORIGIN" "$K" || return 1
  step fresh inst --projects '~/files' "${FLAGS[@]}" --agent-clash replace
  step check inst --check
  step clone-status git -C "$K" status --porcelain

  # what --check has to name: leftovers of an older install, a tool of another system, a note of the user's
  mkdir "$C/skills/old.pre-link"
  f=macos/maclib.sh; ! on_mac || f=wsl/winctl.ps1
  mkdir -p "$C/local-tools"; ln -s "$K/local-tools/$f" "$C/local-tools/${f#*/}"
  printf 'kept from my old machine: %s\n' "/Us""ers/someone/notes" > "$K/my-kept-notes.md"
  step check-leftovers inst --check
  rm -rf "$C/skills/old.pre-link" "$C/local-tools/${f#*/}" "$K/my-kept-notes.md"

  # the layout of an install before v1.3 (whole folders linked), the user's own edits, a new release
  rm -rf "$C/agents" "$C/hooks"
  for f in agents commands hooks; do ln -s "$K/$f" "$C/$f"; done
  ln -s "$K/skills/retired-skill" "$C/skills/retired-skill"
  mkdir -p "$ORIGIN/skills/zz-new-in-release"
  printf -- '---\nname: zz-new-in-release\ndescription: new in 9.1\n---\n' > "$ORIGIN/skills/zz-new-in-release/SKILL.md"
  set_effort "$ORIGIN" max; release v9.1.0
  echo "beta only" > "$ORIGIN/BETA.txt"; release v9.2.0-beta.1
  echo "my own rule" >> "$K/CLAUDE.md"; echo "my own notes" > "$K/my-notes.txt"
  set_effort "$K" low   # the line the release changes too, so the stash pop stops on a conflict
  cp "$C/claude-config.json" "$BATS_FILE_TMPDIR/choices.json"
  step update update_as_documented
  step update-status git -C "$K" status --porcelain
  step tag git -C "$K" describe --tags --exact-match
  step links find "$C" -maxdepth 1 -type l
  step choices diff "$BATS_FILE_TMPDIR/choices.json" "$C/claude-config.json"
  step stash git -C "$K" stash list

  mkdir "$HOME/new place"; N="$HOME/new place/claude-config"
  mv "$K" "$N"; K="$N"
  step moved inst
  step moved-broken broken_links
  mkdir "$HOME/third place"; N="$HOME/third place/claude-config"
  mv "$K" "$N"; K="$N"; rm -f "$C/claude-config.json"
  step moved-again inst
  step moved-again-broken broken_links
  step last-check inst --check
}

# used_home_story: a second home, told it is Windows, where nothing can be linked and the user has files of their own.
used_home_story() {
  local C
  safe_home "$BATS_FILE_TMPDIR/used" || return 1
  export CLAUDE_CONFIG_INSTALL_OS=windows
  C="$HOME/.claude"; K="$HOME/clone"
  copy_repo "$K" && git -C "$K" init -q && git -C "$K" add -A && git_as -C "$K" commit -qm base || return 1
  printf '#!/bin/sh\necho "ln: Operation not permitted" >&2\nexit 1\n' > "$HOME/.local/bin/ln"; chmod +x "$HOME/.local/bin/ln"
  mkdir -p "$C/skills/run-agent" "$HOME/my-mod"
  echo "my own run-agent" > "$C/skills/run-agent/SKILL.md"
  cp "$FIX/install/used-settings.json" "$C/settings.json"
  step used inst --projects "$HOME/files" --terminal --statusline squid --settings merge
  step used-settings cat "$C/settings.json"
  step used-check inst --check
  # an update of the repo reaches the copies on the next run; a copy the user edited stays theirs
  echo "updated line" | tee -a "$K/agents/planner.md" "$K/agents/worker.md" "$K/skills/review-skill/SKILL.md" >/dev/null
  echo "your line" >> "$C/agents/worker.md"
  step used-update inst
}
