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

# opus-max R3, R9: the request an agent logged (a3affbde) replayed: the full model id and max survive the time:
# answer, which takes only the time words, and the job stores both as real flags
@test "a full model id and max survive a time: answer and are scheduled as --model/--effort" {
  local id
  step "worker \".\" in $T/sibling claude-opus-5-5 max at 10:50 PM | time: at 10:50 PM"
  has "$output" "^scheduled #[0-9]*: cd '$T/sibling' \&\& claude --agent worker \".\" --model claude-opus-5-5 --effort max --name \"worker: sibling (claude-opus-5-5)\" at 10:50 PM ET (at 10:50 PM, in 4h 50m)\$"
  never '(sonnet, default)'
  id="$(sed -n 's/^scheduled #\([0-9]*\):.*/\1/p' <<<"$output")"
  has "$(python3 "$RA_SRC/jobs.py" argv "$id" | tr '\0' ' ')" '^claude --agent worker \. --model claude-opus-5-5 --effort max --name '
  step 'worker claude-opus-5-5 max the day after tomorrow 3pm | time: in 45h'
  has "$output" '^scheduled #[0-9]*: claude --agent worker "." --model claude-opus-5-5 --effort max --name "worker: repo (claude-opus-5-5)" at 3:00 PM ET (in 45h, in 45h 0m)$'
}

# opus-max R9: a word goes with a time: answer only when the time parser reads it as part of the time; a model word
# with digits never does, and an unknown word with digits is asked about
@test "a time: answer removes only the time words: never a model id, never an unknown word with digits" {
  step 'worker claude-opus-5-5 max confirm the day after tomorrow 3pm'
  has "$output" "^Resolve the time words \`the day after\` (and the parser's own reading \`tomorrow 3pm\`, which your answer replaces) in: worker claude-opus-5-5 max confirm the day after tomorrow 3pm yourself"
  step 'worker claude-opus-5-5 max confirm the day after tomorrow 3pm | time: in 45h'
  asks 'Schedule?'
  says 'Schedule: claude --agent worker "." --model claude-opus-5-5 --effort max --name "worker: repo (claude-opus-5-5)" at 3:00 PM ET (in 45h, in 45h 0m)'
  says "--step 'worker claude-opus-5-5 max confirm in 45h | '"
  step 'worker v2 the day after tomorrow 3pm | time: in 45h'
  asks 'Unsure'
  says 'I could not place `v2` in: worker v2 in 45h.'
}

# opus-max R10: an effort outside the list is not passed; the confirm question and the run line end with ignored:
@test "an unknown effort starts on the agent's default and the confirm and run lines end with an ignored: line" {
  printf -- '---\nmodel: sonnet\neffort: medium\n---\n' > "$T/agents/worker.md"
  step 'worker effort extreme confirm'
  asks 'Run?'
  says 'Replace this session with: claude --agent worker "." --name "worker: repo (sonnet)"'
  has "$output" '? ignored: effort "extreme" (started on medium)$'
  never '\-\-effort'
  echo "# effort extreme, confirm line: $(grep 'ignored:' <<<"$output" | head -1)" >&3
  step 'worker effort extreme in 10m'
  has "$output" '^scheduled #[0-9]*: claude --agent worker "." --name "worker: repo (sonnet)" (sonnet, default) at 6:10 PM ET (in 10m, in 10m) ignored: effort "extreme" (started on medium)$'
  echo "# effort extreme, scheduled line: $(grep '^scheduled #' <<<"$output")" >&3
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
