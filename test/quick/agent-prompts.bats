#!/usr/bin/env bats
# The agent files: their frontmatter, and the repo files, scripts, tools and agents they send a session to.

load ../helpers/common
load ../helpers/pyhost

# one Python for the file: every python3 the tests start is a fork of it (test/helpers/pyhost.bash)
setup_file() { pyhost_start; }
teardown_file() { pyhost_stop; }

AGENTS="planner worker evaluator researcher report-checker report-writer helper"

setup() {
  temp_home
  MD=()
  local a
  for a in $AGENTS; do MD+=("$REPO/agents/$a.md"); done
}

# field <file> <key>: the value of a one-line key in the frontmatter that opens the file.
field() {
  awk -v k="$2" 'NR==1 { if ($0 != "---") exit; next } /^---$/ { exit }
    index($0, k ": ") == 1 { print substr($0, length(k) + 3) }' "$1"
}

# in_tools <script>: it ships to macOS and to WSL (common/, or one copy in each system's folder), executable.
in_tools() {
  local t="$REPO/local-tools"
  if [ -e "$t/common/$1" ]; then
    test -x "$t/common/$1" || { echo "not executable: local-tools/common/$1"; return 1; }
    return 0
  fi
  test -x "$t/macos/$1" || { echo "missing or not executable: local-tools/macos/$1"; return 1; }
  test -x "$t/wsl/$1" || { echo "missing or not executable: local-tools/wsl/$1"; return 1; }
}

# verbs <script>: every command word the agent files put after that script's name.
verbs() {
  grep -ohE "${1%.sh}\.sh [a-z][a-z|-]*" "${MD[@]}" | awk '{ print $2 }' | tr '|' '\n' | sort -u
}

# labels <shell file>: the words its case statements dispatch on.
labels() {
  sed -nE 's/^ *([a-z][a-z|-]*)\).*/\1/p' "$1" | tr '|' '\n' | sort -u
}

# bats test_tags=feature:agent-prompts
@test "each agent's frontmatter carries the file's name and a description" {
  local a f desc
  for a in $AGENTS; do
    f="$REPO/agents/$a.md"
    assert_file_exist "$f"
    assert_equal "$(head -n 1 "$f")" "---"
    assert_equal "$(field "$f" name)" "$a"
    desc="$(field "$f" description)"
    echo "$a: $desc"
    test "${#desc}" -gt 40
    # install.sh picks an agent up by a name: line among the first five
    head -n 5 "$f" | grep -qx "name: $a"
  done
}

# bats test_tags=feature:agent-prompts
@test "every file an agent reads from the claude-config folder is in the repo" {
  local p n=0
  # claude-config.json is written by the installer; wiki/ is a separate clone
  for p in $(grep -ohE '\$(CFG|REPO)/[A-Za-z0-9_./-]+' "${MD[@]}" | sed -E 's/^\$(CFG|REPO)\///; s/[.]+$//' |
    grep -vE '^(claude-config\.json$|wiki/)' | sort -u); do
    [ -e "$REPO/$p" ]
    n=$((n + 1))
  done
  test "$n" -ge 7
}

# bats test_tags=feature:agent-prompts
@test "every repo file an agent names by a relative path is there" {
  local p n=0
  for p in $(grep -ohE '`(docs|skills|agents|local-tools|helper-mcp)/[A-Za-z0-9_./-]+\.(md|sh|py|mjs|json|jsonl)' "${MD[@]}" |
    tr -d '`' | sort -u); do
    [ -e "$REPO/$p" ]
    n=$((n + 1))
  done
  test "$n" -ge 2
}

# bats test_tags=feature:agent-prompts
@test "every installed script an agent runs comes from the repo" {
  local p n=0 tilde
  tilde="$(printf '\176')"
  for p in $(grep -ohE "$tilde/\.claude/(local-tools|skills)/[A-Za-z0-9_./-]+\.(sh|py|mjs)" "${MD[@]}" |
    sed 's/^.*\.claude\///' | sort -u); do
    echo "$p"
    case "$p" in
      local-tools/*) in_tools "${p#local-tools/}" ;;
      *) test -x "$REPO/$p" ;;
    esac
    n=$((n + 1))
  done
  test "$n" -ge 4
}

# bats test_tags=feature:agent-prompts
@test "every shell script an agent names ships for both macOS and WSL" {
  local s n=0
  for s in $(grep -ohE '[A-Za-z0-9_-]+\.sh' "${MD[@]}" | sort -u); do
    echo "$s"
    if [ -e "$REPO/skills/run-agent/scripts/$s" ]; then
      test -x "$REPO/skills/run-agent/scripts/$s"
    elif [ -e "$REPO/skills/autopilot/scripts/$s" ]; then
      # the evaluator runs the unattended run's merge; skills/ links on every system
      test -x "$REPO/skills/autopilot/scripts/$s"
    else
      in_tools "$s"
    fi
    n=$((n + 1))
  done
  test "$n" -ge 8
}

# bats test_tags=feature:agent-prompts
@test "every window command an agent calls is one the macOS window script handles, every show command one evshow.sh handles" {
  local c s min v have n
  # the evaluator opens a window only when the user asks to see something live, so the agent files name few commands
  for c in "win.sh macos 1" "evshow.sh common 3"; do
    read -r s dir min <<<"$c"
    echo "case: $s"
    have="$(labels "$REPO/local-tools/$dir/$s")"; n=0
    for v in $(verbs "$s"); do
      echo "$s $v"
      printf '%s\n' "$have" | grep -qx -- "$v"
      n=$((n + 1))
    done
    test "$n" -ge "$min"
  done
}

# bats test_tags=feature:agent-prompts
@test "the window commands an agent calls are handled on WSL" {
  local v n=0
  # geom is left out: only the macOS script has it (reported as a product bug)
  for v in $(verbs win.sh | grep -vx geom); do
    echo "win.sh $v"
    if [ "$v" = me ]; then
      grep -qF '[ "${1:-}" = me ]' "$REPO/local-tools/wsl/win.sh"
    else
      grep -qE "^ *'$v' *\{" "$REPO/local-tools/wsl/winctl.ps1"
    fi
    n=$((n + 1))
  done
  test "$n" -ge 1
}

# bats test_tags=feature:agent-prompts
@test "every run-agent option an agent uses is one the script dispatches" {
  local o have n=0
  have="$(sed -n '/^case "\${1:-}" in$/,/^esac$/p' "$REPO/skills/run-agent/scripts/run-agent.sh" |
    sed -nE 's/^ *(--[a-z|-]+)[|)].*/\1/p' | tr '|' '\n')"
  for o in $(grep -ohE 'run-agent\.sh --[a-z-]+' "${MD[@]}" | awk '{ print $2 }' | sort -u); do
    echo "run-agent.sh $o"
    printf '%s\n' "$have" | grep -qx -- "$o"
    n=$((n + 1))
  done
  test "$n" -ge 2
}

# bats test_tags=feature:agent-prompts
@test "every MCP tool an agent names is one its server offers" {
  local ref server tool file n=0
  for ref in $(grep -ohE 'mcp__(run-agent|helper-wiki|research-catalog)__[a-z_]+' "${MD[@]}" | sort -u); do
    server="${ref#mcp__}"
    server="${server%%__*}"
    tool="${ref##*__}"
    case "$server" in
      run-agent) file="$REPO/skills/run-agent/mcp/server.py" ;;
      research-catalog) file="$REPO/planner-mcp/server.py" ;;
      *) file="$REPO/helper-mcp/server.py" ;;
    esac
    run python3 -I "$REPO/test/fixtures/agent-prompts/mcp_tools.py" "$file"
    assert_success
    echo "$ref"
    printf '%s\n' "$output" | grep -qx -- "$tool"
    n=$((n + 1))
  done
  test "$n" -ge 7
}

# bats test_tags=feature:agent-prompts
@test "the planner's pick server path leads from its own file to the server, and no skill carries the pick" {
  local rel
  rel="$(grep -oE '/\.\./[A-Za-z0-9_./-]+server\.py' "$REPO/agents/planner.md")"
  assert_equal "$rel" "/../planner-mcp/server.py"
  [ -e "$REPO/agents$rel" ]
  test -x "$REPO/planner-mcp/server.py"
  # the pick is a tool of planner sessions only: a skill of that name would be listed in every session
  [ ! -e "$REPO/skills/research-catalog" ]
  field "$REPO/agents/planner.md" tools | tr -d ' ' | tr ',' '\n' | grep -qx 'mcp__research-catalog__\*'
}

# bats test_tags=feature:agent-prompts
@test "the planner names no agent-style file: earlier practices reach it through the pick" {
  run grep -niE 'agent-style|agent definition' "$REPO/agents/planner.md" "$REPO/agents/researcher.md"
  assert_failure
}

# bats test_tags=feature:agent-prompts
@test "the planner's research text keeps one name per thing and reasons that hold for any user" {
  local p="$REPO/agents/planner.md" r="$REPO/agents/researcher.md"
  # "round" alone is a round of questions; research sent again is a "research round" in both files
  run grep -nE 'A further round|further round would|send a round for|another round for' "$p" "$r"
  assert_failure
  grep -qF 'A further research round:' "$p"
  grep -qF 'further research round' "$r"
  # a reason is one that holds for whoever installs the file, not something one user once said
  run grep -nF 'has asked not to be handed' "$p"
  assert_failure
  # each researcher has its own part and list, and the cost of one more is named
  grep -qF 'its own fact list' "$p"
  grep -qF 'each one is paid for' "$p"
  # the typed-answer rule is stated once, with what "materially different" means
  assert_equal "$(grep -c 'holds for a typed answer too' "$p")" "0"
  grep -qF 'a different requirement or done-check' "$p"
  # the two skill files are read whole: each is reached through another file
  grep -qF 'SKILL.md` in full' "$p"
  grep -qF 'judge-loop-pilot/SKILL.md` in full' "$REPO/skills/judge-loop-setup/SKILL.md"
}

# bats test_tags=feature:agent-prompts
@test "a pick for a kind of thing returns the earlier research that holds its practices" {
  # No real claude: a stand-in answers with the catalog lines that share a word with the request, as each picking
  # call would, so the test follows the request through the catalog to the returned paths and starts no model.
  local root="$BATS_TEST_TMPDIR/files" bin="$BATS_TEST_TMPDIR/bin"
  mkdir -p "$TEST_HOME/.claude" "$bin" "$root/one/plans/research" "$root/two/plans/research"
  printf '{"projects": "%s"}\n' "$root" > "$TEST_HOME/.claude/claude-config.json"
  printf '# Practices for a widget report\nAnswers: which practices a widget report follows\n' \
    > "$root/one/plans/research/widget-report-practices.md"
  printf '# Ferry timetables\nAnswers: when the ferry leaves\n' > "$root/two/plans/research/ferry.md"
  cat > "$bin/claude" <<'FAKE'
#!/usr/bin/env python3
import json, re, sys
prompt = sys.stdin.read()
words = set(re.findall(r"[a-z]+", prompt.rsplit("Request: ", 1)[1].lower()))
lines = prompt.split("<catalog>\n")[1].split("</catalog>")[0].splitlines()
hit = [l.split("\t")[0] for l in lines if words & set(re.findall(r"[a-z]+", l.split("\t", 1)[1].lower()))]
print(json.dumps({"type": "result", "is_error": False, "result": "\n".join(hit)}))
FAKE
  chmod +x "$bin/claude"
  PATH="$bin:$PATH" run python3 "$REPO/planner-mcp/catalog.py" pick "widget report"
  assert_success
  assert_equal "$(printf '%s\n' "$output" | sed -n 1p)" \
    "$root/one/plans/research/widget-report-practices.md	which practices a widget report follows"
  assert_equal "$(printf '%s\n' "$output" | grep -c "^$root/")" 1
  # a kind nothing earlier covers: the sentence planner.md's "Research" section tells the planner to act on
  PATH="$bin:$PATH" run python3 "$REPO/planner-mcp/catalog.py" pick "zeppelin"
  assert_failure
  assert_output --regexp "^No pick was made: "
}

# bats test_tags=feature:agent-prompts
@test "the helper's wiki server path leads from its own file to the server" {
  local rel
  rel="$(grep -oE '/\.\./[A-Za-z0-9_./-]+server\.py' "$REPO/agents/helper.md")"
  assert_equal "$rel" "/../helper-mcp/server.py"
  [ -e "$REPO/agents$rel" ]
}

# bats test_tags=feature:agent-prompts
@test "every agent that another agent starts exists" {
  local a n=0
  for a in $( {
    grep -ohE -- '--agent [a-z][a-z-]+' "${MD[@]}" | awk '{ print $2 }'
    sed -n 's/^tools:.*Agent(\([^)]*\)).*/\1/p' "${MD[@]}" | tr -d ' ' | tr ',' '\n'
  } | sort -u); do
    echo "$a"
    assert_equal "$(field "$REPO/agents/$a.md" name)" "$a"
    n=$((n + 1))
  done
  test "$n" -ge 5
  grep -qF '`researcher` subagent' "$REPO/agents/planner.md"
  grep -qF '`subagent_type` `report-checker`' "$REPO/agents/report-writer.md"
  assert_equal "$(field "$REPO/agents/researcher.md" name)" "researcher"
  assert_equal "$(field "$REPO/agents/report-checker.md" name)" "report-checker"
}

# bats test_tags=feature:agent-prompts
@test "the planner can start the researcher it is told to use" {
  local f="$REPO/agents/planner.md"
  grep -q '`researcher` subagent' "$f"
  field "$f" tools | tr -d ' ' | tr ',' '\n' | grep -qE '^Agent(\(.*researcher.*\))?$'
}

# bats test_tags=feature:agent-prompts
@test "the worker's start has it make the repo and its .gitignore before it builds" {
  local start; start="$(sed '/^## Who you answer to$/,$d' "$REPO/agents/worker.md")"
  test -n "$start"
  grep -q '^## Who you answer to$' "$REPO/agents/worker.md"
  grep -qF '`git init`' <<<"$start"
  grep -qF '`.gitignore`' <<<"$start"
  # the handoff it pairs with sets up nothing
  run grep -nE '^[^#]*(git init|info/exclude)' "$REPO/skills/run-agent/scripts/run-agent.sh"
  assert_failure
}

# bats test_tags=feature:agent-prompts
@test "the catalog opens a projects folder written in Git Bash form on Windows, through cygpath" {
  # Windows Python cannot open /c/... or /tmp/...; the path is read from a file, because Git Bash rewrites
  # such a path when it is an argument. Off Windows a stand-in cygpath answers; on Windows the real one does.
  local bin="$BATS_TEST_TMPDIR/bin" real="$BATS_TEST_TMPDIR/real"
  mkdir -p "$bin" "$real"
  printf '#!/bin/sh\n[ "$1" = -m ] && [ "$2" = /gitbash/files ] && echo "%s"\n' "$real" > "$bin/cygpath"
  chmod +x "$bin/cygpath"
  opens() {
    printf '%s' "$1" > "$BATS_TEST_TMPDIR/path.txt"
    PATH="$bin:$PATH" python3 -c '
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = m.native(open(sys.argv[2], encoding="utf-8").read(), windows=(sys.argv[3] == "windows"))
print(p if sys.argv[4:] else os.path.isdir(p))' "$REPO/planner-mcp/catalog.py" "$BATS_TEST_TMPDIR/path.txt" "${@:2}"
  }
  run opens "$real" windows; assert_success; assert_output True
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) return 0 ;; esac
  run opens /gitbash/files windows; assert_success; assert_output True
  run opens /gitbash/files windows show; assert_success; assert_output "$real"
  # off Windows a path stays as written
  run opens /gitbash/files linux show; assert_success; assert_output /gitbash/files
}

# bats test_tags=feature:agent-prompts
@test "the catalog starts the claude Git Bash would start on Windows: .exe or .cmd as it is, a bare script through sh" {
  local d="$BATS_TEST_TMPDIR/p"
  mkdir -p "$d/empty" "$d/npm" "$d/native" "$d/sh"
  : > "$d/npm/claude"; : > "$d/npm/claude.cmd"; : > "$d/native/claude.exe"; : > "$d/sh/claude"
  printf '#!/bin/sh\n' > "$d/sh/sh"; chmod +x "$d/sh/sh"
  printf '%s\n' "$d" > "$BATS_TEST_TMPDIR/path.txt"
  PATH="$d/sh:$PATH" run python3 -c '
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("c", sys.argv[1]); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
d = c.native(open(sys.argv[2], encoding="utf-8").read().strip())
j = lambda *names: os.pathsep.join(os.path.join(d, n) for n in names)
print(c.claude_program(windows=False, path=j("npm")))
print(os.path.basename(c.claude_program(windows=True, path=j("empty", "npm", "native"))[0]))
print(os.path.basename(c.claude_program(windows=True, path=j("native", "npm"))[0]))
bare = c.claude_program(windows=True, path=j("empty", "sh", "native"))
print(os.path.basename(bare[0]).lower().replace(".exe", ""), bare[1:3], os.path.isfile(bare[3]), os.path.basename(os.path.dirname(bare[3])))
print(c.claude_program(windows=True, path=j("empty")))' "$REPO/planner-mcp/catalog.py" "$BATS_TEST_TMPDIR/path.txt"
  assert_success
  assert_equal "$(printf '%s\n' "$output" | tr -d '\r')" "['claude']
claude.cmd
claude.exe
sh ['-c', 'exec \"\$0\" \"\$@\"'] True sh
['claude']"
}
