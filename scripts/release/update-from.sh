#!/usr/bin/env bash
# usage: scripts/release/update-from.sh <tag> [--edited]      (scripts/release/update-from.sh v1.3.1)
# The update a user of the real release <tag> gets to this clone's HEAD, in a scratch home: <tag> is installed there,
# HEAD is tagged v<pyproject's version> in a scratch copy of this repo only (the real clone gets no tag), and
# UPDATING.md's own commands, read out of the page, move the install to it. --edited makes the user's settings.json
# one they changed by hand before the update (a merge then keeps their hook entries).
# Prints install.sh --check's result, the recorded version and what the updated settings.json holds of this
# release's two settings changes. Exits 0 only when --check ends `all checks passed` and the recorded version is
# pyproject's. Nothing outside the scratch folder is written; `claude` there is a stand-in that only keeps the list of
# MCP servers.
set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FROM="${1:?usage: update-from.sh <tag> [--edited]}"
EDITED="${2:-}"
WANT="$(sed -n 's/^version *= *"\(.*\)"/\1/p' "$REPO/pyproject.toml" | head -1)"

stop() {
  echo "update-from.sh: $*" >&2
  exit 2
}
fail() {
  printf '%s\n' "${*:-failed}" >&2
  return 1
}

# update: steps 3 to 8 of the page (without gh) on the clone $K; a stash only when the clone has changes, as step 5 says
update() {
  local PAGE="$REPO/UPDATING.md" REPO="$K" TAG stashed=0
  # shellcheck disable=SC2034  # the page's commands read it
  TAG="$(do_step 3 'git -C "$REPO" ls-remote')" || return 1
  echo "step 3 found $TAG"
  do_step 4 'git -C "$REPO" fetch' || return 1
  if [ -n "$(do_step 5 'git -C "$REPO" status --porcelain')" ]; then
    do_step 5 'git -C "$REPO" stash push' && stashed=1 || return 1
  fi
  do_step 6 'git -C "$REPO" merge --ff-only' > /dev/null || return 1
  if [ "$stashed" -eq 1 ] && ! do_step 7 'git -C "$REPO" stash pop'; then
    do_step 7 'python3 "$REPO/bin/resolve-kept-edits.py"' && do_step 7 'git -C "$REPO" stash drop' || return 1
  fi
  (do_step 8 'cd "$REPO" && ./install.sh')
}

git -C "$REPO" rev-parse -q --verify "refs/tags/$FROM" > /dev/null || stop "no tag $FROM in $REPO (git fetch --tags origin)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/update-from.XXXXXX")" || stop "no scratch folder"
trap 'rm -rf "${WORK:?}"' EXIT

# the page's commands: page_step, command_in, do_step
# shellcheck source=test/helpers/install.bash
source "$REPO/test/helpers/install.bash"

export HOME="$WORK/home" TZ=UTC LC_ALL=C
unset CLAUDE_CONFIG_DIR CLAUDE_CODE_PLUGIN_DIRS
mkdir -p "$HOME/.claude" "$HOME/.local/bin" "$HOME/files"
# the stand-in claude: `mcp add` and `mcp remove` keep ~/.claude.json as the real one does; every other call does nothing
cat > "$HOME/.local/bin/claude" << 'PY'
#!/usr/bin/env python3
import json, os, sys

words = sys.argv[1:]
path = os.path.expanduser("~/.claude.json")
if words[:1] == ["mcp"] and words[1:2] in (["add"], ["remove"]):
    state = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    servers = state.setdefault("mcpServers", {})
    if words[1] == "add":
        cut = words.index("--")
        servers[words[cut - 1]] = {"type": "stdio", "command": words[cut + 1], "args": words[cut + 2 :]}
    else:
        servers.pop(words[-1], None)
    json.dump(state, open(path, "w", encoding="utf-8"), indent=2)
PY
chmod +x "$HOME/.local/bin/claude"
export PATH="$HOME/.local/bin:$PATH"
git config --global user.name update-from
git config --global user.email update-from@example.invalid

# the scratch origin: this clone's commits and tags, HEAD as main, tagged as the release it will be
ORIGIN="$WORK/Gidntsquia/claude-config"
HEAD_SHA="$(git -C "$REPO" rev-parse HEAD)"
git clone -q --no-local "$REPO" "$ORIGIN" 2> /dev/null || git clone -q "$REPO" "$ORIGIN" || stop "no scratch copy of $REPO"
git -C "$ORIGIN" checkout -q -B main "$HEAD_SHA" || stop "no main at $HEAD_SHA"
! git -C "$ORIGIN" rev-parse -q --verify "refs/tags/v$WANT" > /dev/null || echo "v$WANT is released already: the scratch copy's tag moves to HEAD"
git -C "$ORIGIN" tag -f -a "v$WANT" -m "v$WANT" "$HEAD_SHA" > /dev/null || stop "no tag v$WANT in the scratch copy"

# the user's clone, as it is after installing <tag>
K="$HOME/files/claude-config"
git clone -q "$ORIGIN" "$K" || stop "no clone"
git -C "$K" checkout -q -B main "$FROM" || stop "no checkout of $FROM"
echo "== install of $FROM ($(git -C "$K" rev-parse --short HEAD)) into $HOME"
# shellcheck disable=SC2088  # install.sh opens the ~ itself
(cd "$K" && ./install.sh --projects '~/files' --no-terminal --statusline squid --settings merge --agent-clash replace) > "$WORK/install.out" 2>&1 ||
  {
    cat "$WORK/install.out"
    stop "the install of $FROM failed"
  }
tail -2 "$WORK/install.out"
echo "recorded version before: $(python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("version"))' "$HOME/.claude/claude-config.json")"
if [ "$EDITED" = --edited ]; then
  python3 - "$HOME/.claude/settings.json" << 'PY'
import json, sys
path = sys.argv[1]
settings = json.load(open(path, encoding="utf-8"))
settings["effortLevel"] = "low"
text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
open(path + ".mine", "w", encoding="utf-8").write(text)
PY
  rm -f "$HOME/.claude/settings.json" && mv "$HOME/.claude/settings.json.mine" "$HOME/.claude/settings.json"
  echo "settings.json: edited by hand (effortLevel low)"
fi

echo "== update by UPDATING.md's commands (steps 3 to 8) to v$WANT ($(git -C "$REPO" rev-parse --short HEAD))"
update > "$WORK/update.out" 2>&1 || {
  tail -30 "$WORK/update.out"
  stop "the update failed"
}
grep -E '^step 3|installing claude-config|settings' "$WORK/update.out"

echo "== step 9"
(cd "$K" && ./install.sh --check) > "$WORK/check.out" 2>&1
grep -E '^ *(FAIL|WARN|SKIP)' "$WORK/check.out"
echo "passed: $(grep -cE '^ *PASS' "$WORK/check.out")"
LAST="$(tail -1 "$WORK/check.out")"
echo "--check: $LAST"
echo "tag: $(git -C "$K" describe --tags --exact-match 2>&1)"
RECORDED="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("version"))' "$HOME/.claude/claude-config.json")"
echo "recorded version: $RECORDED"
python3 - "$HOME/.claude/settings.json" << 'PY'
import json, sys
settings = json.load(open(sys.argv[1], encoding="utf-8"))
print("settings.json cleanupPeriodDays:", settings.get("cleanupPeriodDays", "not set"))
matchers = [entry.get("matcher") for entry in settings.get("hooks", {}).get("PostToolUse", [])]
print("settings.json PostToolUse matchers:", ", ".join(str(m) for m in matchers) or "none")
PY

case "$LAST" in *"all checks passed"*) ;; *) exit 1 ;; esac
[ "$RECORDED" = "$WANT" ] || exit 1
