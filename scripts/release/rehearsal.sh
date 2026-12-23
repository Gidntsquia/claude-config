#!/usr/bin/env bash
# usage: scripts/release/rehearsal.sh [out dir]      (default out dir: ./rehearsal-out, which git ignores)
# The dress rehearsal of an update on a machine that has been lived in (the start state is in install-dirty.bash). In
# the image docker-image.sh builds it types README's update sentence into `claude -p` and lets Claude do the rest;
# nothing is fixed by hand. Afterwards it checks that everything of the user's is there and the install is whole.
# It runs on this Mac, in Docker (Colima: `brew install colima docker && colima start`), and nowhere on GitHub.
#   REHEARSAL_FROM=v1.2.1|v1.3.0-beta.5         update only from that release (default: both, one after the other)
#   REHEARSAL_BUDGET_USD, REHEARSAL_MAX_TURNS   caps for each claude run (default 5 and 80)
# <out dir>/<release>/ gets start-state.txt, sentence.txt, transcript.jsonl (claude's stream), transcript.txt (the
# same, readable), results.txt (ok/FAIL lines) and summary.txt (last line PASS or FAIL).
# Exits 0 only when every check of every run passed; 2 when no rehearsal could be run.
#
# The Claude login is a token kept in this Mac's Keychain. It is handed to the container as an environment variable
# for that one run, never written to a file, never put on a command line and never sent to GitHub; every saved file
# is searched for it afterwards.
# --inside <out dir> is the part that runs in the container (CLAUDE_CODE_OAUTH_TOKEN and REHEARSAL_FROM set).
set -u

source "$(dirname "${BASH_SOURCE[0]}")/install-lib.bash"
source "$REPO/scripts/release/install-dirty.bash"

KEYCHAIN_ITEM="claude-config-rehearsal"

stop() {
  printf 'rehearsal.sh: %s\n' "$@" >&2
  exit 2
}

# --- on the Mac ---

read_token() {
  command -v security > /dev/null 2>&1 || stop "no 'security' command: the rehearsal runs on the Mac that holds the Keychain item"
  TOKEN="$(security find-generic-password -s "$KEYCHAIN_ITEM" -w)"
  [ -n "$TOKEN" ] || stop "no Keychain item named $KEYCHAIN_ITEM, so no rehearsal was run." \
    "Make the token once and save it (the second command asks for the token; paste it there):" \
    "    claude setup-token" \
    "    security add-generic-password -U -s $KEYCHAIN_ITEM -a \"\$USER\" -w"
}

# token_verdict <folder>: grep reads the token from a pipe, because `ps` shows a command line
token_verdict() {
  grep -rqF -f <(printf '%s\n' "$TOKEN") "$1"
  case $? in
    0) echo "FAIL rehearsal: a saved file holds the token" ;;
    1) echo "ok   rehearsal: no saved file holds the token" ;;
    *) echo "FAIL rehearsal: the saved files could not all be searched for the token" ;;
  esac
}

# rehearse_in_docker <image> <start release> <its out folder>
rehearse_in_docker() {
  local image="$1" start="$2" out="$3" failed=0 verdict
  rm -rf "${out:?}"
  mkdir -p "$out"
  chmod 777 "$out"
  echo "== rehearsal from $start -> $out"
  CLAUDE_CODE_OAUTH_TOKEN="$TOKEN" docker run --rm -e CLAUDE_CODE_OAUTH_TOKEN -e REHEARSAL_FROM="$start" \
    -e REHEARSAL_BUDGET_USD -e REHEARSAL_MAX_TURNS -v "$out:/out" "$image" \
    bash -lc 'cd ~/claude-config && bash scripts/release/rehearsal.sh --inside /out' || failed=1
  verdict="$(token_verdict "$out")"
  echo "$verdict" | tee -a "$out/results.txt"
  if [[ $verdict == FAIL* ]]; then
    echo "FAIL" >> "$out/summary.txt"
    failed=1
  fi
  return "$failed"
}

rehearse() {
  local out="$1" image start failed=0
  mkdir -p "$out"
  out="$(cd "$out" && pwd)"
  read_token
  docker info > /dev/null || stop "docker is not answering (brew install colima docker && colima start)"
  image="$(bash "$REPO/scripts/release/docker-image.sh")" || stop "the image did not build"
  export REHEARSAL_BUDGET_USD="${REHEARSAL_BUDGET_USD:-5}" REHEARSAL_MAX_TURNS="${REHEARSAL_MAX_TURNS:-80}"
  for start in ${REHEARSAL_FROM:-v1.2.1 v1.3.0-beta.5}; do
    rehearse_in_docker "$image" "$start" "$out/$start" || failed=1
  done
  return "$failed"
}

# --- in the container ---

# latest_release_tag <repository>: the tag UPDATING.md step 3 finds there
latest_release_tag() {
  git ls-remote --tags --refs "$1" 'v*' | sed 's|.*/||' | grep -v -e '-' | sort -V | tail -1
}

# make_origin <bare repository>: where the user's clone looks for the release: the commit under test on main, and as the
# latest release tag, whichever that is. Sets RELEASE_TAG.
# UPDATING.md steps 2 and 3 look at both, and at the path, which holds Gidntsquia/claude-config.
make_origin() {
  mkdir -p "$(dirname "$1")" &&
    git init -q --bare "$1" &&
    git -C "$TARGET_CLONE" push -q "$1" "$TARGET:refs/heads/main" --tags &&
    RELEASE_TAG="$(latest_release_tag "$1")" &&
    git -C "$1" tag -f "$RELEASE_TAG" "$TARGET" > /dev/null
}

# build_start: the user's home, clone and its origin. Every later step needs them, so a step that fails ends it.
build_start() {
  local real_home="$1" origin="$HOME/remotes/Gidntsquia/claude-config.git"
  set_up_home "$HOME" "$real_home" || return 1
  make_target "$HOME/target" || {
    bad "rehearsal: could not build the release commit"
    return 1
  }
  make_origin "$origin" || {
    bad "rehearsal: could not make the origin repository"
    return 1
  }
  make_start_state || return 1
  git -C "$CLONE" tag -d "$RELEASE_TAG"
  git -C "$CLONE" remote set-url origin "$origin"
}

print_start_state() {
  local skill="$HOME/.claude/skills/review-skill" origin
  origin="$(git -C "$CLONE" remote get-url origin)"
  echo "start: claude-config $START installed with its own install.sh ($(git -C "$CLONE" describe --tags)), Claude Code $(claude --version), $(uname -sm)"
  echo "origin: $origin   (latest release tag there: $(latest_release_tag "$origin"))"
  echo "own commits on main (the release has neither):"
  git -C "$CLONE" log --format='  %h %s' "$TARGET..HEAD"
  echo "own side branch: my-experiments at $(git -C "$CLONE" log -1 --format='%h %s' my-experiments)"
  echo "own edits before the update, git status --porcelain in the clone:"
  git -C "$CLONE" status --porcelain | sed 's/^/  /'
  echo "git diff --stat:"
  git -C "$CLONE" diff --stat | sed 's/^/  /'
  echo "own folder in place of a link: ~/.claude/skills/review-skill ($(one_line "$(ls "$skill")"))"
  echo "the user's ~/.claude, lived in:"
  (cd "$HOME/.claude" && find projects history.jsonl plugins -type f | LC_ALL=C sort | sed 's/^/  /')
  echo "own settings file, not a link: $OWN_SETTINGS"
}

# update_with_claude <sentence>: sets CLAUDE_STATUS and CLAUDE_SECONDS
update_with_claude() {
  local began=$SECONDS
  (cd "$HOME/files" && claude -p "$1" --output-format stream-json --verbose --permission-mode bypassPermissions \
    --max-budget-usd "$REHEARSAL_BUDGET_USD" --max-turns "$REHEARSAL_MAX_TURNS" \
    < /dev/null > "$OUT/transcript.raw" 2> "$OUT/claude-stderr.txt")
  CLAUDE_STATUS=$?
  CLAUDE_SECONDS=$((SECONDS - began))
  python3 "$REPO/scripts/release/transcript.py" "$OUT" "$HOME"
}

check_rehearsal() {
  expect "rehearsal: claude -p exited 0 (got $CLAUDE_STATUS)" test "$CLAUDE_STATUS" = 0
  expect "rehearsal: the clone has the tag $RELEASE_TAG and it is the release under test" \
    test "$(git -C "$CLONE" rev-parse "$RELEASE_TAG^{commit}" 2>&1)" = "$TARGET"
  check_after_update
  # UPDATING.md's 1.2.1 -> 1.3 step: the run-agent MCP server starts with uv, and installing it is Claude's step, not the user's
  expect "rehearsal: uv is installed after the update" env PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH" uv --version
}

# summary <FAIL lines while the start state was built>
summary() {
  local extra=""
  [ -z "$(git -C "$REPO" status --porcelain)" ] || extra=" plus uncommitted files"
  echo "from $START, $(TZ=America/New_York date '+%Y-%m-%d %I:%M %p ET'), claude ran $CLAUDE_SECONDS s and exited $CLAUDE_STATUS"
  echo "release under test: $(git -C "$REPO" rev-parse HEAD)$extra"
  echo "$(grep -c '^ok' "$OUT/results.txt") ok, $(grep -c '^FAIL' "$OUT/results.txt") FAIL after the update; $1 FAIL while building the start state"
  if [ "$FAILS" = 0 ]; then
    echo "PASS: no manual fix was made"
  else
    echo "FAIL"
  fi
}

rehearse_inside() {
  local real_home="$HOME" sentence setup_fails
  OUT="$1" START="$REHEARSAL_FROM"
  : "${CLAUDE_CODE_OAUTH_TOKEN:?}" "${REHEARSAL_BUDGET_USD:?}" "${REHEARSAL_MAX_TURNS:?}"
  [ -w "$OUT" ] || stop "cannot write to $OUT (with Colima the out dir must be under your home folder, which is what it shares with the container)"
  sentence="$(sed -n 's/^To update, tell Claude: "\(.*\)"\. The steps.*/\1/p' "$REPO/README.md")"
  [ -n "$sentence" ] || stop "README.md has no 'To update, tell Claude: \"...\"' line"
  printf '%s\n' "$sentence" > "$OUT/sentence.txt"
  HOME="$(mktemp -d "${TMPDIR:-/tmp}/cc-rehearsal.XXXX")" # the container is thrown away, and this home with it
  export HOME PATH="$HOME/.local/bin:$PATH"
  CLONE="$HOME/files/claude-config"
  if ! build_start "$real_home" > "$OUT/setup.txt" 2>&1; then
    tail -5 "$OUT/setup.txt" >&2
    return 1
  fi
  setup_fails=$FAILS
  print_start_state > "$OUT/start-state.txt" 2>&1
  update_with_claude "$sentence"
  check_rehearsal > "$OUT/results.txt" 2>&1
  summary "$setup_fails" > "$OUT/summary.txt"
  cat "$OUT/start-state.txt"
  printf '\n> %s\n\n' "$sentence"
  grep -e '^ok' -e '^FAIL' "$OUT/results.txt"
  echo
  cat "$OUT/summary.txt"
  [ "$FAILS" = 0 ]
}

if [ "${1:-}" = --inside ]; then
  rehearse_inside "$2"
else
  rehearse "${1:-$REPO/rehearsal-out}"
fi
