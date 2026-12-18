#!/usr/bin/env bats
# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# The time phrases /run-agent understands.
# The whole JSON answer of --parse is compared, under a frozen clock (2026-10-22 6:00 PM ET) and a fake usage API.
# A case is one line; a line starting with # is a note on the case below it. Two forms:
#   pcases   <what is typed> => <the fields that differ from a bare worker launch>
#   tcases   <what is typed> => <when it runs, ET> | <the phrase kept> [| <how it was worked out> [| <other fields>]]
# Add a case by adding a line to the list of the behaviour it belongs to.
load ../helpers/common
load ../helpers/pyhost
load ../helpers/run-agent

# one Python for the file: every python3 the tests start is a fork of it (test/helpers/pyhost.bash)
setup_file() { pyhost_start; ra_file_root; }
teardown_file() { ra_file_root_stop; pyhost_stop; }

setup() { ra_setup; ra_clock; }

# bats file_tags=feature:run-agent
AT9='"at":1792717200,"at_text":"at 9pm","at_shown":"9:00 PM ET (at 9pm, in 3h 0m)","run":"S worker . --at 1792717200 --at-text '"'"'at 9pm'"'"'"'
RESETW='"reset":1792714801,"reset_shown":"8:20 PM ET"'
WIN='"at":1792714801,"at_shown":"8:20 PM ET (%s, in 2h 20m)","at_text":"%s","run":"S worker . --at 1792714801 --at-text %s --window"'

@test "/run-agent time: a clock time after at is its next occurrence" {
  pcases <<EOF
worker at 9pm => {$AT9,$RESET}
worker --at 9pm => {$AT9,$RESET}
worker at 9:30pm => {"at":1792719000,"at_text":"at 9:30pm","at_shown":"9:30 PM ET (at 9:30pm, in 3h 30m)","run":"S worker . --at 1792719000 --at-text 'at 9:30pm'",$RESET}
worker at 21:40 => {"at":1792719600,"at_text":"at 21:40","at_shown":"9:40 PM ET (at 21:40, in 3h 40m)","run":"S worker . --at 1792719600 --at-text 'at 21:40'",$RESET}
worker at 2140 => {"at":1792719600,"at_text":"at 2140","at_shown":"9:40 PM ET (at 2140, in 3h 40m)","run":"S worker . --at 1792719600 --at-text 'at 2140'",$RESET}
# at 9 (bare hour, next occurrence = 9 PM)
worker at 9 => {"at":1792717200,"at_text":"at 9","at_shown":"9:00 PM ET (at 9, in 3h 0m)","run":"S worker . --at 1792717200 --at-text 'at 9'",$RESET}
# at 5 (bare hour, 5 PM passed -> 5 AM)
worker at 5 => {"at":1792746000,"at_text":"at 5","at_shown":"5:00 AM ET (at 5, in 11h 0m)","run":"S worker . --at 1792746000 --at-text 'at 5'",$RESET}
# at 5 pm (passed -> tomorrow)
worker at 5 pm => {"at":1792789200,"at_text":"at 5 pm","at_shown":"5:00 PM ET (at 5 pm, in 23h 0m)","run":"S worker . --at 1792789200 --at-text 'at 5 pm'",$RESET}
EOF
}

@test "/run-agent time: a window phrase means the reset, and until bounds it" {
  pcases <<EOF
worker after window => {$(printf "$WIN" 'after window' 'after window' "'after window'"),$RESETW}
worker after the window => {$(printf "$WIN" 'after the window' 'after the window' "'after the window'"),$RESETW}
worker next window => {$(printf "$WIN" 'next window' 'next window' "'next window'"),$RESETW}
worker when the window resets => {$(printf "$WIN" 'when the window resets' 'when the window resets' "'when the window resets'"),$RESETW}
worker after reset => {$(printf "$WIN" 'after reset' 'after reset' "'after reset'"),$RESETW}
worker --after window => {$(printf "$WIN" 'after window' 'after window' "'after window'"),$RESETW}
worker after window until 11pm => {$(printf "$WIN" 'after window' 'after window' "'after window'"),$RESETW,"until":1792724400,"until_shown":"11:00 PM ET","until_text":"until 11pm","run":"S worker . --at 1792714801 --at-text 'after window' --window --until 1792724400"}
EOF
}

@test "/run-agent time: a time that cannot be read, or is already past, is asked about and schedules nothing" {
  pcases <<EOF
# until without a window phrase -> unsure
worker at 9pm until 11pm => {$AT9,$RESET,"unsure":["until 11pm"]}
# unparseable after at -> unsure
worker at 25pm => {"unsure":["at 25pm"]}
# today alone -> unsure
worker today => {"unsure":["today"]}
# tomorrow at 25pm -> unsure
worker tomorrow at 25pm => {"unsure":["tomorrow at 25pm"]}
# today at 5pm (already past) -> unsure
worker today at 5pm => {"unsure":["today at 5pm (already past)"]}
# 3 hours before the window (already past) -> at_error
worker 3 hours before the window => {"at_text":"3 hours before the window","at_error":"3 hours before the window = 5:20 PM ET, already past (window resets 8:20 PM ET)",$RESET}
EOF
}

@test "/run-agent time: a folder after in and a dry run keep their meaning beside a time" {
  pcases <<EOF
# in <dir> still a directory
worker in sibling => {"dir":"$T/sibling","dir_state":"exists","dir_typed":"sibling","command":"claude --agent worker \".\" --name \"worker: sibling (sonnet)\"","run":"S worker . --cwd $T/sibling"}
# dir + at 9pm
worker in ../sibling at 9pm => {"dir":"$T/sibling","dir_state":"exists","dir_typed":"../sibling","command":"claude --agent worker \".\" --name \"worker: sibling (sonnet)\"","at":1792717200,"at_text":"at 9pm","at_shown":"9:00 PM ET (at 9pm, in 3h 0m)",$RESET,"run":"S worker . --cwd $T/sibling --at 1792717200 --at-text 'at 9pm'"}
# dry with model, effort, at
worker fable low effort at 9pm dry => {$FLOW,"dry":1,"at":1792717200,"at_text":"at 9pm","at_shown":"9:00 PM ET (at 9pm, in 3h 0m)",$RESET,"run":"S worker . --at 1792717200 --at-text 'at 9pm' -- --model fable --effort low"}
worker dry run => {"dry":1,$RESET}
worker --dry-run => {"dry":1,$RESET}
EOF
}
