#!/usr/bin/env bats
# One real run of each skill's scripts (autopilot and judge-loop have files of their own) and the plugin mod.
load helpers/common

setup() {
  temp_home
  W="$BATS_TEST_TMPDIR"
}

# why: branch agents/report-writer/build.py:main
@test "smoke report-writer: the small study is built and checked against its data, and cards.mjs parses" {
  local rw="$REPO/agents/report-writer" w="$W/study"
  cp -R "$FIX/report-writer/tiny" "$w"
  export REPORT_LEDGER="$W/ledger.jsonl"
  unset REPORT_WRITER_HOME CLAUDE_CONFIG_DIR
  run python3 -I "$rw/build.py" "$w/report" --data "$w/data" --no-cards
  assert_output --partial "build: 1 card(s), 5 figures used of 5; no cards (--no-cards)"
  run python3 -I "$REPO/agents/evals/report-writer/check.py" "$w/report" --data "$w/data" --mode phone --prose
  assert_output --partial "PASS numbers_match_sources: 5 figures match their sources"
  run node --check "$rw/cards.mjs"
  assert_success
}

# one_process <name of its file> <session id> <pane> <status> [key=value]: a Claude that runs: this test's own process
one_process() {
  local start
  start=$(awk '{ sub(/.*\) /, ""); print $20 }' "/proc/$$/stat" 2> /dev/null) || start=$(TZ=UTC LC_ALL=C ps -o lstart= -p "$$")
  printf '{"pid":%d,"procStart":"%s","sessionId":"%s","tmux":"0:@0.%s","status":"%s","name":"%s"}' \
    "$$" "$start" "$2" "$3" "$4" "${5:-}" > "$RS_SESSIONS/$1.json"
}

# why: branch skills/restore-sessions/scripts/plan.py:main
# bats test_tags=slow
@test "smoke restore-sessions: the sessions of a past shutdown are found, planned, opened again and verified" {
  ! on_windows || skip "restore-sessions is for WSL and drives tmux, which Git Bash lacks"
  local s="$REPO/skills/restore-sessions" fx="$FIX/restore-sessions" stop="2026-10-15 04:56:11" n
  export TZ="EST5EDT,M3.2.0,M11.1.0" FAKE_TMUX_DIR="$W/tmux" FAKE_PROCS="$W/procs" FAKE_BOOTS="$W/boots"
  unset RS_PROJECTS RS_SESSIONS RS_TMUX_L RS_SEED TMUX TMUX_PANE CLAUDE_CODE_AGENT CLAUDE_CODE_SESSION_ID
  mkdir -p "$W/out" "$FAKE_TMUX_DIR/kids" "$FAKE_TMUX_DIR/cap" "$FAKE_TMUX_DIR/on-key"
  PATH="$fx/bin:$PATH"
  date -d @0 +%s > /dev/null 2>&1 || PATH="$fx/gnu:$PATH" # this test's own touch -d
  run bash "$s/scripts/stop-time.sh" "$stop"
  assert_output "$(printf 'stop\tThu 2026-10-15 04:56:11 EDT')"
  run bash "$s/scripts/stop-time.sh" "2026-10-15 04:56"
  assert_output "$(printf 'stop\tThu 2026-10-15 04:56:59 EDT')"
  # a Mac: the last start's own shutdown, and that start itself when macOS noted none (a crash)
  if on_mac; then
    run env RS_PROJECTS="$W/none" RS_SESSIONS="$W/none" python3 -c '
import sys
sys.path.insert(0, sys.argv[1])
from mac_boots import BOOT, SHUTDOWN, read_record, times
print(times([(BOOT, 5), (SHUTDOWN, 8), (BOOT, 9)]), times([(BOOT, 5), (BOOT, 9)]), times([(BOOT, 9)]), len(read_record()) > 0)
' "$s/scripts"
    assert_output "[('stop', 8), ('boot', 9), ('prev', 5)] [('stop', 9), ('boot', 9), ('prev', 5)] [] True"
  fi
  cp -R "$s/evals/shutdown-2026-10-15" "$W/eval"
  bash "$W/eval/setup.sh"
  bash "$s/scripts/find-sessions.sh" "$stop" "$W/eval" > "$W/cand.tsv"
  assert_equal "$(awk -F'\t' '$9 == "open at stop" { print $1 }' "$W/cand.tsv")" "$(cat "$s/evals/shutdown-2026-10-15/expected.txt")"

  # idle for hours, each with the process file it left behind: two in one repo, one in a plans/ folder, an assistant.
  # One more ended the evening before, one two days before.
  local id="0000-4000-8000-000000000001" w="$TEST_HOME/work"
  export RS_PROJECTS="$W/p" RS_SESSIONS="$W/s" RS_SEED=1
  mkdir -p "$w/alpha/.git" "$w/beta/.git" "$RS_SESSIONS"
  python3 "$fx/mksession.py" "$W/p" "aaaaaaaa-$id" "$w/alpha" "2026-10-15 01:50:00" end=tool_use \
    + "bbbbbbbb-$id" "$w/alpha" "2026-10-15 01:51:00" agent=planner mode=plan \
    + "cccccccc-$id" "$w/beta/plans" "2026-10-15 01:52:00" \
    + "dddddddd-$id" "$w/desk" "2026-10-15 01:53:00" agent=assistant \
    + "eeeeeeee-$id" "$w/beta" "2026-10-14 21:00:00" agent=evaluator \
    + "ffffffff-$id" "$w/gone by" "2026-10-13 01:00:00"
  n=4194400 # above any pid
  for session in aaaaaaaa bbbbbbbb cccccccc dddddddd; do
    n=$((n + 1))
    echo "{\"pid\":$n,\"procStart\":\"1\",\"sessionId\":\"$session-$id\"}" > "$RS_SESSIONS/$n.json"
    touch -d "2026-10-15T04:00:00-04:00" "$RS_SESSIONS/$n.json"
  done
  bash "$s/scripts/find-sessions.sh" "$stop" > "$W/cand.tsv"
  # typed in an assistant session, in pane 0:1.1 of the window a terminal opens
  local plan=(bash "$s/scripts/plan.sh" --candidates "$W/cand.tsv" --out "$W/out")
  printf '0\t1\t1\t%%0\tclaude\t100\n0\t1\t2\t%%1\tbash\t101\n0\t1\t3\t%%2\tbash\t102\n' > "$FAKE_TMUX_DIR/panes"
  export TMUX=/tmp/fake,1,0 TMUX_PANE=%0
  CLAUDE_CODE_AGENT=assistant run "${plan[@]}"
  assert_success
  assert_output --partial "| 0:1.2 | aaaaaaaa-$id | "$'\176'"/work/alpha | worker | sonnet-5-5 | auto | yes |"
  assert_output --partial "| 0:1.3 | bbbbbbbb-$id | "$'\176'"/work/alpha | planner | sonnet-5-5 | plan | no |"
  assert_output --partial "| 0:1.4 | cccccccc-$id | "$'\176'"/work/beta/plans | worker |"
  refute_output --partial "0:1.5"
  run grep swap "$W/out/ops.tsv"
  assert_failure
  run cat "$W/out/rest.json"
  assert_output '{"recent": ["desk assistant", "beta evaluator"], "others": 0, "problems": []}'
  # named: one that ended two days before, by id and by words; and a name nobody has
  run "${plan[@]}" --only --fix "keep ffffffff"
  assert_success
  assert_output --partial "| ffffffff-$id |"
  run "${plan[@]}" --only --fix "keep the gone by worker" --fix "also banana bread"
  assert_equal "$status" 3
  assert_output --partial "| ffffffff-$id |"
  assert_output --partial "CORRECTION NOT APPLIED: not found: banana bread"

  # nine sessions: nothing is opened before the user is asked
  rm "$FAKE_TMUX_DIR/panes"
  for n in 1 2 3 4 5 6 7 8 9; do set -- "$@" + "$n$n$n$n$n$n$n$n-$id" "$w/p$n" "2026-10-15 04:56:08"; done
  shift
  python3 "$fx/mksession.py" "$W/nine" "$@"
  RS_PROJECTS="$W/nine" run bash "$s/scripts/restore.sh" --stop "$stop"
  assert_equal "$status" 4
  assert_equal "${lines[0]}" "stop at Thu 2026-10-15 04:56:11 EDT"
  assert_equal "${lines[1]}" "ask: 9 sessions were open. Reopen them?"
  assert_equal "${lines[10]}" "p9 worker"
  run grep -E "new-session|send-keys" "$FAKE_TMUX_DIR/calls.log"
  assert_failure

  # apply types one resume line into an idle pane, with the model the session was using
  printf '0\t0\t0\t%%0\tbash\t100\n' > "$FAKE_TMUX_DIR/panes"
  echo '$ ' > "$FAKE_TMUX_DIR/cap/%0"
  printf 'resume\t0:0\t%%0\t%s\t%s\tclaude-sonnet-5-5\n' "$w/alpha" "aaaaaaaa-$id" > "$W/out/ops.tsv"
  RS_NO_WT=1 run bash "$s/scripts/apply.sh" "$W/out"
  assert_success
  grep -F "cd '$w/alpha' && claude --resume aaaaaaaa-$id --model claude-sonnet-5-5" "$FAKE_TMUX_DIR/calls.log"

  # verify: what became of eight sessions, each in a folder named for it and cut off mid-task
  local dim=$'\e[2m' cap="$FAKE_TMUX_DIR/cap" keys="$FAKE_TMUX_DIR/on-key" case_
  box() { printf '──── worker ─\n❯\302\240%s\n─────────────\n  auto mode on\n' "$1"; }
  menu=$'─────\n  This session is 6h 3m old.\n\n  ❯ 1. Resume from summary (instant, recommended)\n    2. Resume full session as-is\n'
  : > "$W/out/plan.tsv"
  : > "$W/out/panes-final.tsv"
  : > "$FAKE_TMUX_DIR/panes"
  rm "$RS_SESSIONS"/*.json
  n=0
  for case_ in hint typed taken shell summary second stuck busy; do
    n=$((n + 1))
    mkdir "$w/$case_"
    printf '0:1.%d\tclaude\tnew pane\t%%%d\t%s\t%s\tworker\t\t\tyes\t\t\n' "$n" "$n" "$case_" "$w/$case_" >> "$W/out/plan.tsv"
    printf '%%%d\t%%%d\t0:1.%d\t0:1.%d\n' "$n" "$n" "$n" "$n" >> "$W/out/panes-final.tsv"
    printf '0\t1\t%d\t%%%d\t%s\t%d\n' "$n" "$n" "$([ $case_ = shell ] && echo bash || echo claude)" "$$" >> "$FAKE_TMUX_DIR/panes"
    [ $case_ = shell ] || one_process "$case_" "$case_" "%$n" idle
    box "" > "$cap/%$n"
    # a prompt that is taken makes the session busy
    echo "sed -i.bak 's/\"idle\"/\"busy\"/' '$RS_SESSIONS/$case_.json'" > "$keys/%$n.Continue"
  done
  box "${dim}Try \"fix it\"" > "$cap/%1"
  box "half a thought" > "$cap/%2"
  one_process taken another %3 busy "worker: newcomer"
  printf '$ claude --resume shell\nNo conversation found with session ID: shell\n$ \n' > "$cap/%4"
  for n in 5 6 7; do printf '%s' "$menu" > "$cap/%$n"; done
  box "" > "$W/empty-box"
  echo "cp '$W/empty-box' '$cap/%5'" > "$keys/%5.Enter"
  : > "$keys/%6.Enter"
  echo "cp '$W/empty-box' '$cap/%6'" > "$keys/%6.1"
  : > "$keys/%7.Enter"
  : > "$keys/%7.1"
  one_process busy busy %8 busy
  echo '{"recent": ["desk assistant"], "others": 12, "problems": ["not found: banana bread"]}' > "$W/out/rest.json"
  run bash "$s/scripts/verify.sh" "$W/out" --speed 20
  assert_output "hint worker → 0:1.1, continued
typed worker → 0:1.2
taken worker → 0:1.3, now worker: newcomer
summary worker → 0:1.5, continued
second worker → 0:1.6, continued
busy worker → 0:1.8, mid-task, not continued
recent, say \"also <name>\": desk assistant
12 others not reopened
not found: banana bread
not back: shell worker (No conversation found)
blocked on the summary menu: stuck worker"
  run grep -E "send-keys -t %[2348] (Continue|Enter|1)" "$FAKE_TMUX_DIR/calls.log"
  assert_failure
}

# why: branch skills/test-speedup/scripts/measure.sh:detect
@test "smoke test-speedup: it names the runner of a project and times one run of its tests" {
  local m="$REPO/skills/test-speedup/scripts/measure.sh"
  export TMPDIR="$W/tmp" FAKE_LOG="$W/runner.log" PATH="$FIX/test-speedup/rspec-bin:$PATH"
  unset CAP_SECONDS FAKE_STATUS
  mkdir -p "$TMPDIR" "$W/a" "$W/b"
  : > "$W/a/go.mod"
  echo 'gem "rspec"' > "$W/b/Gemfile"
  cd "$W/a"
  run bash "$m" detect
  assert_output "go"
  cd "$W/b"
  run bash "$m" detect
  assert_output "rspec"
  RESULT_FILE="$W/result" run bash "$m" baseline 2
  assert_success
  assert_output --partial "COUNT=7"
  a_line '^WALL_SECONDS=[0-9]+'
  assert_equal "$(tail -1 "$W/result")" "DONE"
}

# header <SKILL.md>: sets output to its lines between the first two `---`
header() {
  local line
  output=""
  {
    IFS= read -r line
    while IFS= read -r line && [ "$line" != --- ]; do output+="$line"$'\n'; done
  } < "$1"
}

# why: branch skills/*/SKILL.md:frontmatter
@test "smoke doc-skills: every skill is named after its folder and says when to use it" {
  local f d n=0
  for f in "$REPO"/skills/*/SKILL.md; do
    d="${f%/SKILL.md}"
    n=$((n + 1))
    header "$f"
    a_line "^name: ${d##*/}$"
    a_line "^description: .{40}"
  done
  [ "$n" -ge 9 ] || fail "only $n skills found"
  header "$REPO/skills/code-cleanup/SKILL.md"
  a_line "^disable-model-invocation: true$"
}

# why: branch mods/defer-artifact/hooks:describe
@test "smoke defer-artifact: the Artifact tool is described as deferred and other tools are left alone" {
  command -v node > /dev/null 2>&1 || skip "node missing"
  run node "$FIX/defer-artifact/host.mjs" "$REPO/mods/defer-artifact" \
    '[{"tool":"Artifact","description":"Publish a page"}]' '[{"tool":"Bash","description":"Run a command"}]'
  assert_success
  assert_output --partial '"results":[{"description":"Publish a page","inputSchema":{"type":"object"},"isDeferred":true}]'
  assert_output --partial '"results":[{"description":"Run a command","inputSchema":{"type":"object"}}]'
}
