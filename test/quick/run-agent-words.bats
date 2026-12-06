#!/usr/bin/env bats
# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# What /run-agent understands from what people typed: flag spellings, quotes, pasted lines, typos, stray words.
# The whole JSON answer of --parse is compared, under a frozen clock (2026-10-22 6:00 PM ET) and a fake usage API.
# A case is one line, `<what is typed> => <the fields that differ from a bare worker launch>`; a line starting
# with # is a note on the case below it. Add a case by adding a line to the list of the behaviour it belongs to.
load ../helpers/common
load ../helpers/run-agent

setup() { ra_setup; ra_clock; export RUN_AGENT_NO_RETRY=1; }
teardown() { ra_teardown; }

# bats file_tags=feature:run-agent
EVP='"agent":"evaluator","prompt":"I’m on my phone","command":"claude --agent evaluator \"I’m on my phone\" --name \"evaluator: repo (opus)\"","run":"S evaluator '"'"'I’m on my phone'"'"'"'

@test "/run-agent words: a pasted claude --agent line is read like the short form" {
  pcases <<EOF
# claude --agent evaluator '.'
claude --agent evaluator "." => {"agent":"evaluator","command":"claude --agent evaluator \".\" --name \"evaluator: repo (opus)\"","run":"S evaluator ."}
# full claude command with em-dash flags
claude --agent worker "." —model fable —effort medium => {$FL}
# full claude command, trailing dot
claude --agent evaluator ".". => {"agent":"evaluator","command":"claude --agent evaluator \".\" --name \"evaluator: repo (opus)\"","run":"S evaluator ."}
EOF
}

@test "/run-agent words: confirm, Confirm and --confirm, before or after the prompt, ask before the run" {
  pcases <<EOF
# key=value, spaced =, commas, confirm
worker, model=fable effort = medium, confirm => {$FL,"confirm":1}
# confirm before em-dash flags
worker confirm —model fable —effort medium => {$FL,"confirm":1}
# full claude command, capital Confirm
claude --agent evaluator "." Confirm => {"agent":"evaluator","confirm":1,"command":"claude --agent evaluator \".\" --name \"evaluator: repo (opus)\"","run":"S evaluator ."}
# confirm before the curly prompt
evaluator confirm “I’m on my phone” => {$EVP,"confirm":1}
# confirm after the curly prompt
evaluator “I’m on my phone” confirm => {$EVP,"confirm":1}
# --confirm flag
evaluator “I’m on my phone” --confirm => {$EVP,"confirm":1}
worker "." confirm => {"confirm":1}
worker --confirm => {"confirm":1}
EOF
}

@test "/run-agent words: a misspelt word is corrected when exactly one known word is close" {
  pcases <<EOF
# fabel -> fable
worker fabel low => {$FLOW,"corrections":["fabel -> fable"]}
# efort lo -> effort low
worker efort lo => {"flags":"--effort low","corrections":["efort -> effort","lo -> low"],"command":"claude --agent worker \".\" --effort low --name \"worker: repo (sonnet)\"","run":"S worker . -- --effort low"}
# wroker -> worker
wroker fable => {"flags":"--model fable","corrections":["wroker -> worker"],"command":"claude --agent worker \".\" --model fable --name \"worker: repo (fable)\"","run":"S worker . -- --model fable"}
EOF
}

@test "/run-agent words: a path under the home folder" {
  load ../fixtures/run-agent/tilde
  pcheck "$TILDE_FILES" "$(printf '%s' "$TILDE_FILES_WANT" | sed 's/"exists"/"missing"/')"
  mkdir "$TEST_HOME/files"
  pcheck "$TILDE_FILES" "$TILDE_FILES_WANT"
}

@test "/run-agent words: two directories -> error" {
  load ../fixtures/run-agent/tilde
  pcheck "$TILDE_TWO" "$TILDE_TWO_WANT"
}
