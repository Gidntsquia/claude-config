# Moved here from test/quick/run-agent-step.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# bats file_tags=feature:run-agent
# The confirm state machine (--step): the script applies the answers, the model only asks. Frozen clock
# 2026-10-22 6:00 PM ET; the window resets at 8:20 PM ET.
load ../helpers/common
load ../helpers/run-agent

setup() { ra_setup; ra_clock; export RUN_AGENT_NO_RETRY=1; }
teardown() { ra_teardown; }

step() { run ra --step "$1"; }
scheduled() { has "$output" '^scheduled #[0-9]*: '; }
asks() { has "$output" "header \"$1\""; }
says() { grep -qF -- "$1" <<<"$output" || { echo "missing: $1"; echo "$output"; return 1; }; }
never() { no grep -qi -- "$1" <<<"$output"; }

@test "once nothing is left to ask the script schedules the run itself, and later answers are not read" {
  local c
  for c in 'worker zzqx in 10m | Drop it' 'fable low in 10m | worker'; do
    echo "case: $c"
    step "$c"; scheduled
  done
  unset RUN_AGENT_NOW
  for c in 'worker in 10m confirm | Yes' 'worker in 10m confirm | Yes | ignored'; do
    echo "case: $c"
    step "$c"; scheduled
  done
}

# old: step: session 'two hours before the window' -> scheduled without confirm, no question | step: jobs names the derivation too
@test "'two hours before the window' schedules without a question, and --jobs shows how the time was worked out" {
  step 'worker fable low two hours before the window'
  has "$output" '^scheduled #[0-9]*: claude --agent worker "." --model fable --effort low --name "worker: repo (fable)" at 6:20 PM ET (two hours before window 8:20 PM, in 20m)$'
  never AskUserQuestion
  has "$(ra --jobs)" 'at 6:20 PM ET (two hours before window 8:20 PM, in 20m)  \[sleeping'
}

# old: step: haiku's time answer -> scheduled at once (no confirm typed)
@test "the resolved time schedules at once" {
  step 'worker fable low the day after tomorrow 3pm | time: in 45h'
  has "$output" '^scheduled #[0-9]*: .* at 3:00 PM ET (in 45h, in 45h 0m)$'
}

@test "an answer that settles the open question leads to the confirm question" {
  echo "case: worker zzqx confirm | Drop it"
  step 'worker zzqx confirm | Drop it'
  asks 'Run?'
  says 'Replace this session with: claude --agent worker "." --name "worker: repo (sonnet)"'
  says "--step 'worker confirm | '"
  echo "case: fable low confirm | worker"
  step 'fable low confirm | worker'
  asks 'Run?'
  says '--model fable --effort low'
}

# old: step: three answers without a run -> nothing changed + type by hand
@test "after three unusable answers nothing changes and you are told to type it by hand" {
  step 'worker zzqx confirm | foo1 | foo2 | foo3'
  has "$output" '^nothing changed$'
  has "$output" '^type it by hand'
}
