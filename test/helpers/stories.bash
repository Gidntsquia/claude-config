#!/usr/bin/env bash
# stories.bash <folder> <name>...   run each named story (a long scenario whose steps several tests read), one after the
# other. A story's steps are kept in <folder>/<name>/ (`step`), its own output in <folder>/<name>.log, and
# <folder>/<name>/end is written when it is over. test/run starts all of them beside the tests; a test file run on its
# own starts its own (`story <name>` in its setup_file, helpers/common.bash).
BATS_TEST_DIRNAME="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
. "$BATS_TEST_DIRNAME/helpers/common.bash"
. "$BATS_TEST_DIRNAME/helpers/install.bash"
. "$BATS_TEST_DIRNAME/helpers/autopilot.bash"

# the two MCP servers with the real `mcp` package, asked for their tools over stdio as Claude Code asks
story_servers() {
  command -v uv >/dev/null 2>&1 || return 0
  temp_home "$BATS_FILE_TMPDIR/home"
  export UV_CACHE_DIR="$(HOME="$REAL_HOME" uv cache dir)"
  mkdir -p "$TEST_HOME/.claude/skills"
  ln -s "$REPO/skills/run-agent" "$TEST_HOME/.claude/skills/run-agent"
  # --script makes an environment for each path, 1 s in every new clone, and leaves it in the user's uv cache; this reads
  # the same packages out of the server's first lines and makes one for that list
  local s
  for s in assistant/mcp helper-mcp; do
    step "${s%%[/-]*}" python3 "$FIX/mcp-list-tools.py" uv run --no-project --python '>=3.12' --quiet --with-requirements "$REPO/$s/server.py" python "$REPO/$s/server.py"
  done
}

# an install in a container that has nothing but git, python3, tmux and Claude Code
story_docker() {
  local img=claude-config-install-test
  step docker-there docker image inspect "$img"
  [ "$(cat "$BATS_FILE_TMPDIR/step.docker-there.rc")" = 0 ] || return 0
  copy_repo "$BATS_FILE_TMPDIR/clone" && chmod -R a+rX "$BATS_FILE_TMPDIR/clone"   # the container has a user of its own
  step docker docker run --rm --init -v "$BATS_FILE_TMPDIR/clone:/src:ro" "$img" bash -lc '
    rm -rf ~/claude-config && cp -R /src ~/claude-config && cd ~/claude-config && git init -q && git add -A . &&
    ./install.sh --projects ~/files --no-terminal --statusline squid --settings merge && ./install.sh --check'
}

# under bats its pipes are fds 3 and 4: a story's processes must not hold them
exec 3>&- 4>&-
dir="$1"; shift
for name in "$@"; do
  mkdir -p "$dir/$name"
  ( export BATS_FILE_TMPDIR="$dir/$name" BATS_RUN_TMPDIR="${BATS_RUN_TMPDIR:-$dir}"; "story_$name" ) >"$dir/$name.log" 2>&1 </dev/null
  : >"$dir/$name/end"
done
