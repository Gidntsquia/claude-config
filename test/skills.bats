#!/usr/bin/env bats
# One real run of each skill's scripts (autopilot and judge-loop have files of their own) and the plugin mod.
load helpers/common

setup() {
  temp_home
  W="$BATS_TEST_TMPDIR"
}

# why: branch agents/report-writer/build.py:main
@test "smoke report-writer: the small study is built, checked against its data, and preflight finds node" {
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

# why: branch skills/restore-sessions/scripts/plan.py:main
@test "smoke restore-sessions: the sessions of a past shutdown are found, planned, opened again and verified" {
  ! on_windows || skip "restore-sessions is for WSL and drives tmux, which Git Bash lacks"
  local s="$REPO/skills/restore-sessions" fx="$FIX/restore-sessions" stop="2026-10-15 04:56:11"
  export TZ="EST5EDT,M3.2.0,M11.1.0" FAKE_TMUX_DIR="$W/tmux" FAKE_PROCS="$W/procs" FAKE_BOOTS="$W/boots"
  unset RS_PROJECTS RS_SESSIONS RS_TMUX_L RS_SEED
  mkdir -p "$W/out" "$FAKE_TMUX_DIR/kids" "$FAKE_TMUX_DIR/cap" "$FAKE_TMUX_DIR/cap-shell"
  PATH="$fx/bin:$PATH"
  date -d @0 +%s > /dev/null 2>&1 || PATH="$fx/gnu:$PATH" # the scripts are written for GNU date and touch
  run bash "$s/scripts/stop-time.sh" "$stop"
  assert_output "$(printf 'stop\tThu 2026-10-15 04:56:11 EDT')"
  cp -R "$s/evals/shutdown-2026-10-15" "$W/eval"
  bash "$W/eval/setup.sh"
  bash "$s/scripts/find-sessions.sh" "$stop" "$W/eval" > "$W/cand.tsv"
  assert_equal "$(cut -f1 "$W/cand.tsv")" "$(cat "$s/evals/shutdown-2026-10-15/expected.txt")"
  # two sessions stopped in folders that exist; one was planning
  local a=aaaaaaaa-0000-4000-8000-000000000001 b=bbbbbbbb-0000-4000-8000-000000000002 w="$TEST_HOME/work"
  mkdir -p "$w/alpha" "$w/beta"
  python3 "$fx/mksession.py" "$W/p" "$a" "$w/alpha" "2026-10-15 04:50:00" end=tool_use + "$b" "$w/beta" "2026-10-15 04:51:00" agent=planner mode=plan
  bash "$s/scripts/find-sessions.sh" "$stop" "$W/p" > "$W/cand.tsv"
  RS_SEED=1 run bash "$s/scripts/plan.sh" --candidates "$W/cand.tsv" --out "$W/out" --projects "$W/p" --stop "$stop"
  assert_success
  assert_output --partial "| 0:1.2 | $a | "$'\176'"/work/alpha | worker | sonnet-5-5 | auto | yes |"
  assert_output --partial "| 0:1.3 | $b | "$'\176'"/work/beta | planner | sonnet-5-5 | plan | no |"
  # apply types one resume line into an idle pane, with the model the session was using
  printf '0\t0\t0\t%%0\tbash\t100\n' > "$FAKE_TMUX_DIR/panes"
  echo '$ ' > "$FAKE_TMUX_DIR/cap/%0"
  printf 'resume\t0:0\t%%0\t%s\t%s\tclaude-sonnet-5-5\n' "$w/alpha" "$a" > "$W/out/ops.tsv"
  RS_NO_WT=1 run bash "$s/scripts/apply.sh" "$W/out"
  assert_success
  grep -F "cd '$w/alpha' && claude --resume $a --model claude-sonnet-5-5" "$FAKE_TMUX_DIR/calls.log"
  # verify reads the pane back: the right agent passes, another one fails
  printf '0:0\tclaude\tidle pane\t%%0\t%s\t%s\tworker\tclaude-sonnet-5-5\tauto\tyes\t\t\n' "$a" "$w/alpha" > "$W/out/plan.tsv"
  printf '%%0\t%%0\t0:0\t0:0\n' > "$W/out/panes-final.tsv"
  printf '0\t0\t0\t%%0\tclaude\t100\n' > "$FAKE_TMUX_DIR/panes"
  echo "\$ cd '$w/alpha' && claude --resume $a --model claude-sonnet-5-5" > "$FAKE_TMUX_DIR/cap-shell/%0"
  printf '──────── worker ──\n❯ \n  auto mode on   Sonnet 5.5\n' > "$FAKE_TMUX_DIR/cap/%0"
  LC_ALL=en_US.UTF-8 run bash "$s/scripts/verify.sh" "$W/out" --no-wait --no-screenshot
  assert_output --partial "PASS 0:0 claude aaaaaaaa: prompt shown; agent worker; mode auto; model Sonnet 5.5"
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

# why: branch skills/*/SKILL.md:frontmatter
@test "smoke doc-skills: every skill is named after its folder and says when to use it" {
  local f d n=0
  for f in "$REPO"/skills/*/SKILL.md; do
    d="${f%/SKILL.md}"
    n=$((n + 1))
    run sed -n '2,/^---$/p' "$f"
    a_line "^name: ${d##*/}$"
    a_line "^description: .{40}"
  done
  [ "$n" -ge 9 ] || fail "only $n skills found"
  run sed -n '2,/^---$/p' "$REPO/skills/code-cleanup/SKILL.md"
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
