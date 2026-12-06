# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# bats file_tags=feature:run-agent
# Scheduled runs: scheduling, listing, cancelling, firing at the stored time, and the fallbacks.
load ../helpers/common
load ../helpers/run-agent

setup() { ra_setup; ra_tmux_setup; : > "$RA_OUT"; }
teardown() { ra_teardown; }
setup_file() { ra_file_server; }
teardown_file() { ra_file_server_stop; }

no_jobs() { assert_equal "$(ra --jobs)" "no scheduled runs"; }
in_tmux() { export TMUX="$(TM display -p '#{socket_path}'),0,0" TMUX_PANE="$(TM display -p -t t '#{pane_id}')"; }
sched_id() { grep -o '^scheduled #[0-9]*' <<<"$1" | tr -dc 0-9; }

# old: runner: no usage API / parse.py --reset call at fire time
@test "the runner never asks for the reset time when it fires" {
  run grep -n 'reset' "$RA_SRC/runner.sh"
  refute_output --regexp 'parse\.py|\$P|--reset'
}

# A window run's time is fixed when it is scheduled. When a window ends the API already reports the next window's
# reset (run_at + 18000); the runner must not ask, wait or skip.
window_run_fires_at_its_time() {  # <seconds from run_at to "until">
  local u="$1" R fired
  R=$(( $(date +%s) + 7 )); usage_at "$R"
  keys "'$S' worker '.' --at $R --at-text 'after window' --window --until $(( R + u )) -- --model fable > '$T/sched.out' 2>&1"
  ra_id "$T/sched.out"
  ra_asleep "$ID"
  assert_equal "$(jget "$ID" run_at)" "$R"
  usage_at $(( R + 18000 ))
  assert_file_exist "$RUN_AGENT_HOME/jobs/$ID.json"   # still pending: the API moved before the run fired
  logged 75 "  #$ID  "
  fired=$(date +%s)
  # 'woke N s after' allows up to 19 s here and 75 s from the clock below, which also holds the runner's wait for
  # claude to start: loaded macOS runners logged more than 15 s after the due time (3 of 300 runs). The fault
  # guarded against is a skip or an hour's sleep
  fhas "$LOG" "  #$ID  fired  $SHOWN  (due $(python3 "$RA_SRC/parse.py" --fmt-s "$R") live, woke 1\{0,1\}[0-9] s after)\$"
  [ $(( fired - R )) -le 75 ]
  no grep -q "  #$ID  \(skipped\|fired late\)" "$LOG"
  claude_ran 'arg=worker: repo (fable)'
  assert_equal "$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['run_at'])" "$RUN_AGENT_HOME/done/$ID.json")" "$R"
}

# old: sched: --need-tmux outside tmux -> exit 1 | sched: --need-tmux Relaunch line (no tmux)
@test "--need-tmux outside tmux schedules nothing and says how to do it by hand" {
  run ra worker '.' --at 0 --at-text 'after window' --window --need-tmux
  assert_failure 1
  assert_equal "$(line 1 "$output")" "not scheduled — not in tmux"
  assert_equal "$(printf '%s\n' "$output" | tail -n 1)" "Relaunch: not scheduled — not in tmux; run /run-agent worker after window to schedule it by hand"
  no_jobs
}
