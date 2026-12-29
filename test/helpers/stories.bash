#!/usr/bin/env bash
# stories.bash <folder> <name>...   run each named story (a long scenario whose steps several tests read), one after the
# other. A story's steps are kept in <folder>/<name>/ (`step`), its own output in <folder>/<name>.log, and
# <folder>/<name>/end is written when it is over. test/run starts all of them beside the tests; a test file run on its
# own starts its own (`story <name>` in its setup_file, helpers/common.bash).
BATS_TEST_DIRNAME="$(cd "${BASH_SOURCE[0]%/*}/.." && pwd -P)"
. "$BATS_TEST_DIRNAME/helpers/common.bash"
. "$BATS_TEST_DIRNAME/helpers/install.bash"
. "$BATS_TEST_DIRNAME/helpers/autopilot.bash"
. "$BATS_TEST_DIRNAME/helpers/run-agent.bash"

# the two MCP servers with the real `mcp` package, asked for their tools over stdio as Claude Code asks
story_servers() {
  command -v uv > /dev/null 2>&1 || return 0
  temp_home "$BATS_FILE_TMPDIR/home"
  UV_CACHE_DIR="$(HOME="$REAL_HOME" uv cache dir)"
  export UV_CACHE_DIR
  mkdir -p "$TEST_HOME/.claude/skills"
  ln -s "$REPO/skills/run-agent" "$TEST_HOME/.claude/skills/run-agent"
  # --script makes an environment for each path, 1 s in every new clone, and leaves it in the user's uv cache; this reads
  # the same packages out of the server's first lines and makes one for that list
  local s server
  for s in assistant/mcp helper-mcp; do
    server="$REPO/$s/server.py"
    step "${s%%[/-]*}" python3 "$FIX/mcp-list-tools.py" \
      uv run --no-project --python '>=3.12' --quiet --with-requirements "$server" python "$server"
  done
}

# an install in a container that has nothing but git, python3, tmux and Claude Code; without the image docker says so
story_docker() {
  command -v docker > /dev/null 2>&1 || return 0
  copy_repo "$BATS_FILE_TMPDIR/clone" && chmod -R a+rX "$BATS_FILE_TMPDIR/clone" # the container has a user of its own
  step docker docker run --pull never --rm --init -v "$BATS_FILE_TMPDIR/clone:/src:ro" claude-config-install-test bash -lc '
    cp -R /src ~/clone && cd ~/clone && git init -q && git -c core.looseCompression=0 add -A . &&
    ./install.sh --projects ~/files --no-terminal --statusline squid --settings merge && ./install.sh --check'
}

# under bats its pipes are fds 3 and 4: a story's processes must not hold them
exec 3>&- 4>&-
dir="$1"
shift
for name in "$@"; do mkdir -p "$dir/$name"; done # all now: a test file that finds no folder starts the story itself
for name in "$@"; do
  SECONDS=0
  (
    export BATS_FILE_TMPDIR="$dir/$name" BATS_RUN_TMPDIR="${BATS_RUN_TMPDIR:-$dir}"
    "story_$name"
  ) > "$dir/$name.log" 2>&1 < /dev/null
  echo "$SECONDS" > "$dir/$name.seconds" # for the lane's limit (test/runner/times.py)
  : > "$dir/$name/end"
done
