#!/usr/bin/env bats
# statusline.sh: the line Claude Code draws, from the JSON it pipes in.

load helpers/common

# a temp folder and a project folder for each test, all made in one start of mkdir
setup_file() { mkdir -p "$BATS_FILE_TMPDIR"/{1,2,3,4,5,6,7,8,9,10,11,12,13,14,15}/{tmp,my-project}; }
setup() {
  temp_home
  export TMPDIR="$BATS_FILE_TMPDIR/$BATS_TEST_NUMBER/tmp"
  P="$BATS_FILE_TMPDIR/$BATS_TEST_NUMBER/my-project"
  unset CLAUDE_STATUSLINE_THEME CLAUDE_STATUSLINE_NF
}

# line [extra JSON members]: draw the bar for project $P, colour codes removed. The one program it starts is the
# status line: its text is read back and cleaned by bash itself.
line() {
  local json
  json="{\"workspace\":{\"current_dir\":\"$P\",\"project_dir\":\"$P\"},\"model\":{\"display_name\":\"${MODEL:-Sonnet 5}\"}${1:+,$1}}"
  bash "$REPO/statusline.sh" <<< "$json" > "$TMPDIR/raw"
  IFS= read -r -d '' RAW < "$TMPDIR/raw" || true
  RAW="${RAW%$'\n'}"
  # one colour code after the other: bash 3.2 took 0.15 s a line over an extglob pattern for them
  local rest="$RAW" code=$'\033['
  output=""
  while [[ $rest == *"$code"* ]]; do
    output+="${rest%%"$code"*}"
    rest="${rest#*"$code"}"
    rest="${rest#*m}"
  done
  # shellcheck disable=SC2034  # the assertions read it
  output+="$rest"
}

# limits <5 hour %> <7 day %>: sets LIMITS, the JSON member with both
limits() { printf -v LIMITS '"rate_limits":{"five_hour":{"used_percentage":%s},"seven_day":{"used_percentage":%s}}' "$1" "$2"; }

# bats test_tags=feature:statusline
@test "statusline: it shows the project folder and the model, dropping a default version number" {
  line
  assert_output --partial "my-project |"
  assert_output --partial "| Sonnet |"
  refute_output --partial "Sonnet 5"
  MODEL="Sonnet 5.5" line
  assert_output --partial "| Sonnet 5.5 |"
}

# bats test_tags=feature:statusline
@test "statusline: the reasoning effort is drawn as a gauge beside the model" {
  line '"effort":{"level":"high"}'
  assert_output --partial "| Sonnet ◑ |"
}

# bats test_tags=feature:statusline
@test "statusline: in a git folder it shows the branch, cut short past 20 characters" {
  git -C "$P" init -q
  git -C "$P" symbolic-ref HEAD refs/heads/short-one
  line
  assert_output --partial "| short-one |"
  git -C "$P" symbolic-ref HEAD refs/heads/a-very-long-branch-name-indeed
  line
  assert_output --partial "| a-very-long-branch-… |"
}

# bats test_tags=feature:statusline
@test "statusline: the 5 hour usage always shows, the weekly figure only from 70 percent" {
  limits 12 69
  line "$LIMITS"
  assert_output --partial "| 5h 12% |"
  refute_output --partial "7d"
  limits 12 70
  line "$LIMITS"
  assert_output --partial "| 5h 12% 7d 70% |"
  # context % and the 5-hour reset in US Eastern: 4102444800 is 2100-01-01 00:00 UTC, 7:00 PM the evening before
  line '"context_window":{"used_percentage":41.6},"rate_limits":{"five_hour":{"used_percentage":12,"resets_at":4102444800}}'
  assert_output --partial "| ctx 42% 5h 12% →7:00PM |"
  # before the next session's first reply the remembered reset time still shows
  line
  assert_output --partial "| 5h 12% →7:00PM |"
  # why: branch statusline.sh:save_reading
  # every update that brings the limits saves them for the usage guard: both percentages, both reset times and
  # the time of saving; an update without limits (the `line` above) leaves the file as it was
  local saved before now
  before=$(exec date +%s)
  line '"rate_limits":{"five_hour":{"used_percentage":12.5,"resets_at":4102444800},"seven_day":{"used_percentage":71,"resets_at":4102876800}}'
  now=$(exec date +%s)
  read -r five week five_reset week_reset saved < "$HOME/.cache/claude-guard/usage-reading"
  assert_equal "$five $week $five_reset $week_reset" "12.5 71 4102444800 4102876800"
  [ "$saved" -ge "$before" ] && [ "$saved" -le "$now" ]
  line
  assert_equal "$(< "$HOME/.cache/claude-guard/usage-reading")" "12.5 71 4102444800 4102876800 $saved"
  limits 40 5
  line "$LIMITS"
  read -r five week five_reset week_reset saved < "$HOME/.cache/claude-guard/usage-reading"
  assert_equal "$five $week $five_reset $week_reset" "40 5 - -"
}

# bats test_tags=feature:statusline
@test "statusline: usage turns red at 90 percent and not before" {
  limits 89 10
  line "$LIMITS"
  case "$RAW" in *"48;2;204;36;29"*) return 1 ;; esac
  limits 90 10
  line "$LIMITS"
  case "$RAW" in *"48;2;204;36;29"*) ;; *) return 1 ;; esac
  limits 10 89
  line "$LIMITS"
  case "$RAW" in *"48;2;204;36;29"*) return 1 ;; esac
  limits 10 90
  line "$LIMITS"
  case "$RAW" in *"48;2;204;36;29"*) ;; *) return 1 ;; esac
}

# bats test_tags=feature:statusline
@test "statusline: before the first reply it shows the last usage it saw" {
  limits 33 75
  line "$LIMITS"
  line
  assert_output --partial "| 5h 33% 7d 75% |"
}

# bats test_tags=feature:statusline
@test "statusline: --preview lists 25 easter eggs for each theme and rejects another name" {
  run bash "$REPO/statusline.sh" --preview
  assert_success
  local l squid=0 plane=0 drawn=0
  for l in "${lines[@]}"; do
    case "$l" in "squid "*) squid=$((squid + 1)) ;; "plane "*) plane=$((plane + 1)) ;; esac
    if [[ $l =~ ^(squid|plane)\ .*:\ [^\ \|] ]]; then drawn=$((drawn + 1)); fi
  done
  assert_equal "$squid $plane $drawn" "25 25 50"
  # the contented face right after the mascot: bash 3.2 once took its first byte into the variable's name
  assert_output --partial "🦑😌"
  run bash "$REPO/statusline.sh" --preview whale
  assert_failure 1
  assert_output "usage: statusline.sh --preview [squid|plane]"
}

# bats test_tags=feature:statusline
@test "statusline: an ordinary session shows the plain mascot of its theme, one that rolls an easter egg shows that egg" {
  # "s1" rolls above every easter egg band; "s19" into the 455-575 band: the octopus, the prop plane in the plane theme
  local c id lo hi squid plane
  for c in "s1 1245 10000 🦑 ✈️" "s19 455 575 🐙 🛩️"; do
    read -r id lo hi squid plane <<< "$c"
    echo "case: $id"
    printf '%s' "$id" > "$TMPDIR/id"
    read -r roll _ < <(exec cksum "$TMPDIR/id")
    roll=$((roll % 10000))
    [ "$roll" -ge "$lo" ] && [ "$roll" -lt "$hi" ]
    line "\"session_id\":\"$id\""
    assert_output --partial "$squid my-project"
    CLAUDE_STATUSLINE_THEME=plane line "\"session_id\":\"$id\""
    assert_output --partial "$plane my-project"
  done
}

# bats test_tags=feature:statusline
@test "statusline: while guard allow is in force it shows the unlock time in US Eastern" {
  guard="$TEST_HOME/.cache/claude-guard/my-project"
  mkdir -p "$guard"
  echo 1 > "$guard/$(TZ="EST5EDT,M3.2.0,M11.1.0" exec date +%F).count"
  # 4102444800 is 2100-01-01 00:00 UTC, which is 19:00 the evening before in New York
  echo 4102444800 > "$guard/allow"
  line
  assert_output --partial "guard 1/30 unlocked→19:00"
}

# bats test_tags=feature:statusline
@test "statusline: one drawing starts jq once and no awk or tr, so the line is quick" {
  # jq, awk and tr that note their start (test/fixtures/stand-ins/counted) stand before the real ones
  export COUNTED_CALLS="$BATS_TEST_TMPDIR/calls" COUNTED_PATH="$PATH"
  limits 95 91
  PATH="$FIX/stand-ins/counted:$PATH" CLAUDE_STATUSLINE_THEME=Plane line "$LIMITS,\"effort\":{\"level\":\"low\"}"
  assert_output --partial "| 5h 95% 7d 91% |"
  assert_equal "$(< "$BATS_TEST_TMPDIR/calls")" "jq"
}

# bats test_tags=feature:statusline
@test "statusline: a jq that ends its lines with CRLF, as on Windows, draws the same line" {
  REAL_JQ="$(command -v jq)"
  export REAL_JQ
  limits 12 75
  PATH="$FIX/stand-ins/crlf:$PATH" line "$LIMITS,\"effort\":{\"level\":\"high\"}"
  assert_output --partial "my-project | Sonnet ◑ | 5h 12% 7d 75% |"
  case "$RAW" in *$'\r'*) return 1 ;; esac
}
