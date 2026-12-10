#!/usr/bin/env bats
# Moved here from test/quick/run-agent-words.bats: over 5 s there (docs/test-speed.md lists each test).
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

@test "/run-agent words: model, effort and other flags, however they are spelled, become the launch's flags" {
  pcases <<EOF
# key=value, spaced =, commas
worker, model=fable effort = medium, => {$FL}
worker model=fable effort =medium => {$FL}
# em dashes
worker —model fable —effort low => {$FLOW}
# single dashes
worker -model fable -effort low => {$FLOW}
# bare model + '<effort> effort'
worker fable low effort => {$FLOW}
# model+effort
worker, opus+medium effort => {"flags":"--model opus --effort medium","command":"claude --agent worker \".\" --model opus --effort medium --name \"worker: repo (opus)\"","run":"S worker . -- --model opus --effort medium"}
# commas everywhere
worker, model=fable, effort=medium, => {$FL}
# haiku 'could not parse' bare model + em-dash effort
worker fable —effort low => {$FLOW}
# 'model fable, effort medium' words
worker, model fable, effort medium => {$FL}
worker model=opus, effort=medium => {"flags":"--model opus --effort medium","command":"claude --agent worker \".\" --model opus --effort medium --name \"worker: repo (opus)\"","run":"S worker . -- --model opus --effort medium"}
worker "." using opus => {"flags":"--model opus","command":"claude --agent worker \".\" --model opus --name \"worker: repo (opus)\"","run":"S worker . -- --model opus"}
# flag before the agent
--model opus worker "." => {"flags":"--model opus","command":"claude --agent worker \".\" --model opus --name \"worker: repo (opus)\"","run":"S worker . -- --model opus"}
worker yolo => {"flags":"--dangerously-skip-permissions","command":"claude --agent worker \".\" --dangerously-skip-permissions --name \"worker: repo (sonnet)\"","run":"S worker . -- --dangerously-skip-permissions"}
worker with opus yolo resume => {"flags":"--model opus --dangerously-skip-permissions --continue","command":"claude --agent worker \".\" --model opus --dangerously-skip-permissions --continue --name \"worker: repo (opus)\"","run":"S worker . -- --model opus --dangerously-skip-permissions --continue"}
# --force / -f fall where unknown flags fall
worker --force -f => {"flags":"--force -f","command":"claude --agent worker \".\" --force -f --name \"worker: repo (sonnet)\"","run":"S worker . -- --force -f"}
# --name given
worker --name mine => {"flags":"--name mine","command":"claude --agent worker \".\" --name \"mine\"","run":"S worker . -- --name mine"}
EOF
}

# opus-max R6, R8, R9, R10: a full model id and every effort, typed as words or as flags, become real --model/--effort
# flags; a model or effort outside the lists is not passed, the run keeps the default and says so on an ignored: line
@test "/run-agent words: opus max, a full model id and xhigh become --model/--effort; an unknown effort is dropped with an ignored: line" {
  local ID='"flags":"--model claude-opus-5-5 --effort xhigh","command":"claude --agent worker \".\" --model claude-opus-5-5 --effort xhigh --name \"worker: repo (claude-opus-5-5)\"","run":"S worker . -- --model claude-opus-5-5 --effort xhigh"'
  pcases <<EOF
# alias and effort as words
worker opus max => {"flags":"--model opus --effort max","command":"claude --agent worker \".\" --model opus --effort max --name \"worker: repo (opus)\"","run":"S worker . -- --model opus --effort max"}
# a full model id, passed unchanged (never corrected to an alias), and xhigh
worker claude-opus-5-5 xhigh => {$ID}
# the same values as flags
worker --model claude-opus-5-5 --effort xhigh => {$ID}
# the same values as flags after --
worker -- --model claude-opus-5-5 --effort xhigh => {$ID}
# xhigh alone
worker xhigh => {"flags":"--effort xhigh","command":"claude --agent worker \".\" --effort xhigh --name \"worker: repo (sonnet)\"","run":"S worker . -- --effort xhigh"}
# 'on opus at max effort': this at reads no time
worker on opus at max effort "Say hello" => {"prompt":"Say hello","flags":"--model opus --effort max","command":"claude --agent worker \"Say hello\" --model opus --effort max --name \"worker: repo (opus)\"","run":"S worker 'Say hello' -- --model opus --effort max"}
# an effort outside the list (word or flag): not passed, the agent's default stays, the ignored: line names both
worker effort extreme => {"ignored":["effort \"extreme\" (started on default)"],"run":"S worker . --ignored 'effort \"extreme\" (started on default)'"}
worker --effort extreme => {"ignored":["effort \"extreme\" (started on default)"],"run":"S worker . --ignored 'effort \"extreme\" (started on default)'"}
worker opus extreme effort => {"flags":"--model opus","command":"claude --agent worker \".\" --model opus --name \"worker: repo (opus)\"","ignored":["effort \"extreme\" (started on default)"],"run":"S worker . --ignored 'effort \"extreme\" (started on default)' -- --model opus"}
# a model outside the list (word or flag); an effort beside it is kept
worker model gpt5 => {"ignored":["model \"gpt5\" (started on sonnet)"],"run":"S worker . --ignored 'model \"gpt5\" (started on sonnet)'"}
worker --model gpt5 => {"ignored":["model \"gpt5\" (started on sonnet)"],"run":"S worker . --ignored 'model \"gpt5\" (started on sonnet)'"}
worker --model gpt5 --effort max => {"flags":"--effort max","command":"claude --agent worker \".\" --effort max --name \"worker: repo (sonnet)\"","ignored":["model \"gpt5\" (started on sonnet)"],"run":"S worker . --ignored 'model \"gpt5\" (started on sonnet)' -- --effort max"}
EOF
  # with a time: the model id and max both stay, the time is read from its own words only
  tcases <<EOF
worker claude-opus-5-5 max at 10:50 PM => 2026-10-22 22:50 | at 10:50 PM |  | {"flags":"--model claude-opus-5-5 --effort max","command":"claude --agent worker \".\" --model claude-opus-5-5 --effort max --name \"worker: repo (claude-opus-5-5)\"","_run":"-- --model claude-opus-5-5 --effort max"}
EOF
}

@test "/run-agent words: the prompt is what sits in quotes, straight or curly, with its line breaks; planner has no default prompt" {
  pcases <<EOF
# curly quotes
evaluator “I’m on my phone” => {"agent":"evaluator","prompt":"I’m on my phone","command":"claude --agent evaluator \"I’m on my phone\" --name \"evaluator: repo (opus)\"","run":"S evaluator 'I’m on my phone'"}
# newline inside the prompt
planner "line one\nline two" --model opus => {"agent":"planner","prompt":"line one\nline two","flags":"--model opus","command":"claude --agent planner \"line one\nline two\" --model opus --name \"planner: repo (opus)\"","run":"S planner 'line one\nline two' -- --model opus"}
# straight open quote, curly close
claude --agent evaluator "I’m on my phone” => {$EVP}
# planner prompt, straight open, curly close
claude --agent planner "Replan based on plans/EVAL.md” => {"agent":"planner","prompt":"Replan based on plans/EVAL.md","command":"claude --agent planner \"Replan based on plans/EVAL.md\" --name \"planner: repo (fable)\"","run":"S planner 'Replan based on plans/EVAL.md'"}
# newline inside a curly prompt
evaluator “I’m on my\nPhone” => {"agent":"evaluator","prompt":"I’m on my\nPhone","command":"claude --agent evaluator \"I’m on my\nPhone\" --name \"evaluator: repo (opus)\"","run":"S evaluator 'I’m on my\nPhone'"}
# confirm inside the prompt is prompt
worker "confirm" => {"prompt":"confirm","command":"claude --agent worker \"confirm\" --name \"worker: repo (sonnet)\"","run":"S worker confirm"}
# old force words inside the prompt are prompt
worker "go now" => {"prompt":"go now","command":"claude --agent worker \"go now\" --name \"worker: repo (sonnet)\"","run":"S worker 'go now'"}
# bare agent 'planner' (no default prompt)
planner => {"agent":"planner","prompt":"","command":"claude --agent planner --name \"planner: repo (fable)\"","run":"S planner"}
# planner has no default prompt
planner opus => {"agent":"planner","prompt":"","flags":"--model opus","command":"claude --agent planner --model opus --name \"planner: repo (opus)\"","run":"S planner -- --model opus"}
# now = at once, no schedule
worker now => {}
EOF
}

@test "/run-agent words: a word that cannot be placed is asked about, never guessed" {
  pcases <<EOF
# stray words -> unsure
worker . extra words => {"unsure":["extra","words"]}
# zzqx -> unsure
worker zzqx => {"unsure":["zzqx"]}
# lwo (tie low/two-ish) -> unsure
worker fable lwo => {"flags":"--model fable","unsure":["lwo"],"command":"claude --agent worker \".\" --model fable --name \"worker: repo (fable)\"","run":"S worker . -- --model fable"}
worker just do it => {"unsure":["just","do","it"]}
worker "." ! => {"unsure":["!"]}
worker force => {"unsure":["force"]}
worker go => {"unsure":["go"]}
worker yolo-run => {"unsure":["yolo-run"]}
worker no confirm => {"unsure":["no","confirm"]}
# worker! -> the bare ! is unplaceable
worker! fable => {"flags":"--model fable","unsure":["!"],"command":"claude --agent worker \".\" --model fable --name \"worker: repo (fable)\"","run":"S worker . -- --model fable"}
EOF
}
