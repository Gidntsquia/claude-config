#!/usr/bin/env bats
# Phone-width pictures from the real Firefox, headless (no window opens). macOS with Firefox installed.

load ../helpers/common
load ../helpers/evaluator-tools
load ../helpers/phone-keep

setup() {
  [ "$(uname -s)" = Darwin ] || skip "macOS only: elsewhere phone-shot.sh takes its picture with Node, not Firefox"
  [ -x /Applications/Firefox.app/Contents/MacOS/firefox ] || skip "Firefox is not installed in /Applications"
  evt_setup
  PH="$W/ph"; mkdir "$PH"
  export TMPDIR="$W/tmp"
  unset PHONE_FIREFOX_APP PHONE_PORT_WAIT PHONE_SETTLE_MS PHONE_OVERLAY_SCROLLBARS
}

teardown() { evt_cleanup; }

# one tmux server for the file: session evt-phone, which has printed a green word. The two terminal tests read it.
setup_file() {
  phone_keep_start   # one Firefox for the file's pictures; the tests of a start and of other scroll bars take their own
  [ "$(uname -s)" = Darwin ] && [ -x /Applications/Firefox.app/Contents/MacOS/firefox ] || return 0
  command -v tmux >/dev/null 2>&1 || return 0
  export PHONE_TMUX_DIR="$(mktemp -d /tmp/evt.XXXXXX)"
  (
    unset TMUX TMUX_PANE; export TMUX_TMPDIR="$PHONE_TMUX_DIR"
    without_bats_fds tmux -f /dev/null new-session -d -s evt-phone -x 100 -y 40 >/dev/null 2>&1
    tmux send-keys -t evt-phone "printf '\\033[32mgreen\\033[0m\\n'" Enter
  )
}
teardown_file() {
  if [ -n "${PHONE_TMUX_DIR:-}" ]; then
    TMUX_TMPDIR="$PHONE_TMUX_DIR" tmux kill-server >/dev/null 2>&1
    rm -rf "$PHONE_TMUX_DIR"
  fi
  phone_keep_stop
}

none_running() { ! pgrep -f -- "$(evt_re "$W/tmp/phone-ff-")" >/dev/null; }
size() { python3 -c 'import struct,sys; b=open(sys.argv[1],"rb").read(24); print("%dx%d" % struct.unpack(">II", b[16:24]))' "$1"; }

# shoot <name> <kind> <source> [more]: take the picture; it succeeded, and its Firefox is gone afterwards
shoot() {
  local n="$1"; shift
  evo "$LT/common/phone-shot.sh" "$PH/$n" "$@"
  [ "$rc" = 0 ] || return 1
  wait_until 10 none_running || { echo "the headless Firefox is still running"; return 1; }
}

three_screens() {
  printf '<!doctype html><meta name="viewport" content="width=device-width"><style>html,body{margin:0}div{height:2300px;background:linear-gradient(#fff,#36c)}</style><div>three screens</div>' > "$PH/three.html"
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "a page of three screens becomes three phone-width pictures and nothing else" {
  three_screens
  shoot 01-three html "$PH/three.html"
  assert_equal "$out" "png $PH/01-three-p1.png 780x1688
png $PH/01-three-p2.png 780x1688
png $PH/01-three-p3.png 780x1224"
  assert_equal "$(size "$PH/01-three-p1.png")" 780x1688
  assert_equal "$(size "$PH/01-three-p2.png")" 780x1688
  assert_equal "$(size "$PH/01-three-p3.png")" 780x1224
  assert_file_not_exist "$PH/01-three.png"
  run find "$PH" -name 'tmp-*'
  assert_output ""
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "pictures stay 780 wide where the Mac always shows scroll bars" {
  three_screens
  export PHONE_OVERLAY_SCROLLBARS=0
  unset PHONE_KEEP
  shoot 01b-bars html "$PH/three.html"
  has "$out" "png $PH/01b-bars-p3.png 780x1224"
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "a short page becomes one picture no taller than a screen; a one-line page's picture ends near the text" {
  local c name max
  printf '<!doctype html><meta name="viewport" content="width=device-width"><p id="o"></p><script>document.getElementById("o").textContent=innerWidth+" "+devicePixelRatio+" "+matchMedia("(max-width:400px)").matches</script>' > "$PH/02-short.html"
  printf '<!doctype html><meta name="viewport" content="width=device-width"><p>one line</p>' > "$PH/02b-one.html"
  for c in "02-short 1688" "02b-one 599"; do
    read -r name max <<<"$c"
    echo "case: $name"
    shoot "$name" html "$PH/$name.html"
    has "$out" "png $PH/$name.png 780x"
    h=${out##*x}
    [ "$h" -ge 240 ] && [ "$h" -le "$max" ]
  done
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "a Markdown file, a long text file, a range of its lines and a web address each become phone-width pictures" {
  printf '# Title\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n- item\n' > "$PH/doc.md"
  seq 1 400 > "$PH/long.txt"
  three_screens
  local c name want
  for c in "03-md|03-md.png 780x|md|$PH/doc.md" "04-text|04-text-p1.png 780x16|text|$PH/long.txt" \
      "05-range|05-range.png 780x|text|$PH/long.txt|10-12" "07-url|07-url-p3.png 780x1224|url|file://$PH/three.html"; do
    local IFS='|'; set -- $c; unset IFS
    name="$1"; want="$2"; shift 2
    echo "case: $*"
    shoot "$name" "$@"
    has "$out" "png $PH/$want"
  done
}

tall() { size "$1" | cut -dx -f2; }

# The quick tier's range and colour cases swap phone-bidi.py for a copy of the page it is handed (standin:phone-bidi):
# here the real one takes that page.
# bats test_tags=feature:phone-pictures,feature:phone-mac-tool,standin:phone-bidi
@test "the real picture taker draws only the lines of the range it was handed" {
  seq 101 140 > "$PH/long.txt"
  shoot 05b-all text "$PH/long.txt"
  shoot 05b-three text "$PH/long.txt" 10-12
  [ "$(tall "$PH/05b-three.png")" -lt "$(tall "$PH/05b-all.png")" ]
}

green_printed() { TMUX_TMPDIR="$TMUX_DIR" tmux capture-pane -p -t evt-phone | grep -qx 'green'; }

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "a terminal session becomes a phone-width picture" {
  command -v tmux >/dev/null 2>&1 || skip "tmux is not installed"
  unset TMUX TMUX_PANE
  TMUX_DIR="$PHONE_TMUX_DIR"
  export TMUX_TMPDIR="$TMUX_DIR"
  EVT_PATH=$(dirname "$(command -v tmux)")
  wait_until 20 green_printed
  shoot 06-tmux tmux evt-phone
  has "$out" "png $PH/06-tmux.png 780x"
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "text a terminal prints in green stays green in its picture" {
  command -v tmux >/dev/null 2>&1 || skip "tmux is not installed"
  unset TMUX TMUX_PANE
  TMUX_DIR="$PHONE_TMUX_DIR"
  export TMUX_TMPDIR="$TMUX_DIR"
  EVT_PATH=$(dirname "$(command -v tmux)")
  wait_until 20 green_printed
  # the tool beside a picture taker that keeps the page it was handed, as <out>.html
  mkdir "$W/cap"
  cp "$LT/common/phone-shot.sh" "$W/cap/"
  printf 'import shutil, sys\nshutil.copy(sys.argv[2][len("file://"):], sys.argv[1] + ".html")\n' > "$W/cap/phone-bidi.py"
  evo "$W/cap/phone-shot.sh" "$PH/06b-colour" tmux evt-phone
  assert_equal "$rc" 0
  run cat "$PH/06b-colour.html"
  assert_output --partial '<span style="color:#3a3">green</span>'
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "an address that does not answer gives no picture and says why" {
  evo "$LT/common/phone-shot.sh" "$PH/08-bad" url "http://127.0.0.1:1/nothing"
  assert_equal "$rc" 1
  case "$(cat "$W/out" "$W/err")" in
    "phone-shot.sh: no picture: BiDi browsingContext.navigate: "*) ;;
    *) return 1;;
  esac
  run find "$PH" -name '08-*'
  assert_output ""
  wait_until 10 none_running
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "PHONE_STARTS_LOG gets one line per picture: the milliseconds Firefox took to start, and this test file's name" {
  three_screens
  unset PHONE_KEEP   # its own Firefox: the start is what is logged, and shoot sees that Firefox gone afterwards
  export PHONE_STARTS_LOG="$PH/starts"
  shoot 09-log html "$PH/three.html"
  run cat "$PH/starts"
  assert_output --regexp '^[0-9]+ evaluator-phone\.bats$'
}
