# Shared by test/quick/judge-loop-docs.bats and test/machine/judge-loop*.bats: a scratch git project whose plan carries a
# `## Judged loop` section, and a stand-in claude on PATH (test/fixtures/judge-loop/claude).
JL="$REPO/skills/judge-loop/scripts/judge-loop.py"

jl_setup() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) skip "the loop starts shell commands and headless sessions the Unix way" ;;
  esac
  temp_home
  T="$(cd "$BATS_TEST_TMPDIR" && pwd -P)"
  mkdir -p "$T/ctl" "$T/bin"
  cp "$REPO/test/fixtures/judge-loop/claude" "$T/bin/claude"
  chmod +x "$T/bin/claude"
  export FAKE_CTL="$T/ctl" PATH="$T/bin:$PATH"
  export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid
  jl_project proj
}

# jl_project <name>: a new scratch project "$T/<name>" with git and a plans/ folder; the shell moves into it.
jl_project() {
  P="$T/$1"
  mkdir -p "$P/plans"
  git -C "$P" init -q -b main
  printf 'plans/\n' > "$P/.gitignore"
  cd "$P" || return 1
}

# jl_file_setup (in setup_file): jl_setup once for the whole file, so a scenario is built once and each test reads
# what its steps printed (jl_step, jl_saw). A script start costs 0.1 s, and a scenario per test made the file slow.
jl_file_setup() {
  BATS_TEST_TMPDIR="$BATS_FILE_TMPDIR" jl_setup
  JL_OUT="$T/steps"
  mkdir -p "$JL_OUT"
  export T P JL_OUT TEST_HOME HOME
}

# jl_step <name> <command...>: run it in the scenario and keep its output, exit code and the commit of main.
jl_step() {
  local name="$1" rc=0
  shift
  "$@" > "$JL_OUT/$name.out" 2>&1 || rc=$?
  echo "$rc" > "$JL_OUT/$name.rc"
  git rev-parse -q --verify main > "$JL_OUT/$name.head" 2>/dev/null || true
}

# jl_saw <name>: that step's output, exit code and lines, as `run` would have left them.
jl_saw() {
  local l
  output="$(cat "$JL_OUT/$1.out")"
  status="$(cat "$JL_OUT/$1.rc")"
  lines=()
  while IFS= read -r l; do
    if [ -n "$l" ]; then lines+=("$l"); fi
  done <<EOF
$output
EOF
}

# jl_head <name>: the commit main was on after that step.
jl_head() { cat "$JL_OUT/$1.head"; }

# jl_commit <message>: everything in the scratch project becomes one commit.
jl_commit() {
  git add -A
  git commit -qm "$1"
}

# jl_judge_plan [time limit] [references]: a judge-mode plan. The judged file is art.txt, the guard fails when
# `broken` exists.
jl_judge_plan() {
  cat > plans/PLAN.md <<EOF
# Spec: a scratch thing
## Requirements
1. Something.

## Judged loop
Mode: judge
Wanted: a calm picture of a heron standing in shallow water
Capture: \`cp art.txt "\$LOOP_OUT/art.txt"\`
Guard: \`test ! -e broken\`
Time limit: ${1:-2h}
${2:+References: $2}

## Acceptance criteria
- [ ] it passes
EOF
}

# jl_number_plan <direction> <target> [time limit]: a number-mode plan. The metric is the number in n.txt.
jl_number_plan() {
  cat > plans/PLAN.md <<EOF
# Spec: a scratch number

## Judged loop
Mode: number
Wanted: a smaller number
Capture: \`cp n.txt "\$LOOP_OUT/n.txt"\`
Metric: \`cat n.txt\`
Direction: $1
Target: $2
Guard: \`test ! -e broken\`
Time limit: ${3:-2h}
EOF
}

# jl_anchor <name> <text>: one anchor file under plans/loop/anchors/.
jl_anchor() {
  mkdir -p plans/loop/anchors
  printf '%s\n' "$2" > "plans/loop/anchors/$1.txt"
}

# jl_cand <k> <file> <text>: the working tree with <file> holding <text> becomes candidate <k>.
jl_cand() {
  printf '%s\n' "$3" > "$2"
  "$JL" cand "$1" "fault $1" "change $1" >/dev/null
}

# jl_field <column>: that column of plans/loop/results.tsv, one value per row, the header left out.
jl_field() {
  python3 - "$1" <<'PY'
import sys
rows = [l.rstrip("\n").split("\t") for l in open("plans/loop/results.tsv", encoding="utf-8")]
i = rows[0].index(sys.argv[1])
print("\n".join(r[i] for r in rows[1:]))
PY
}

# jl_starts: how many stand-in sessions were started.
jl_starts() {
  if [ -f "$FAKE_CTL/argv.log" ]; then wc -l < "$FAKE_CTL/argv.log" | tr -d ' '; else echo 0; fi
}

# jl_recorded: the scratch project becomes a recorded judge-mode loop of two rounds that passed in the second
# (test/fixtures/judge-loop/two-rounds/), with one reference file.
jl_recorded() {
  cp "$REPO/test/fixtures/judge-loop/two-rounds/PLAN.md" plans/PLAN.md
  cp "$REPO/test/fixtures/judge-loop/two-rounds/ref.txt" ref.txt
  cp -R "$REPO/test/fixtures/judge-loop/two-rounds/loop" plans/loop
}
