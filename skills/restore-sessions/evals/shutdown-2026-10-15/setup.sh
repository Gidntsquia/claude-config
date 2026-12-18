#!/usr/bin/env bash
# Sets the fixture transcripts' mtimes to what they were at the 2026-10-15 04:56:11 EDT stop
# (git checkout does not keep mtimes). Times are epoch seconds, the clock time (EDT) beside each; one perl sets them.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
files=(
  # killed by the stop: last write a few seconds before 04:56:11 ET
  1792054561 ./-srv-demo-files-terminal-pet/f720125e-19b7-4ad5-8943-324c137ba71d.jsonl                        # 04:56:01
  1792054562 ./-srv-demo-files-deadlock-street-brawl-helper/cbf1bb64-ae77-47ca-866b-59585cff517e.jsonl        # 04:56:02
  1792054563 ./-srv-demo-files-pogo-gbl-team-generator/c7a00432-9f38-4988-a9bf-f7e7fa463d9b.jsonl             # 04:56:03
  # closed with /exit just before the stop: written in the window, but must not be listed
  1792054530 ./-srv-demo-files-deadlock-street-brawl-helper/5587f09e-bfe8-450c-be0e-40d089ec5b45.jsonl        # 04:55:30
  # ended hours earlier: their original mtimes
  1792040446 ./-srv-demo-files-claude-config/4c2bf428-624d-4f45-a579-59db3f64b2a0.jsonl                       # 01:00:46
  1792040273 ./-srv-demo-files-archery-simulator/bb8545fa-0f8c-453b-9c80-323aa73166ad.jsonl                   # 00:57:53
)
perl -e 'while (@ARGV) { my ($t, $f) = splice @ARGV, 0, 2; -f $f && utime($t, $t, $f) or die "setup.sh: no $f\n" }' "${files[@]}"
echo "fixture mtimes set"
