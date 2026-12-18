# Shared by the wsl-tools*.bats files: setup and stand-ins (split so each file ends in seconds).
U=Users  # the Windows folder name, apart from its slashes: the personal-path check reads this file too

FX="$REPO/test/fixtures/wsl-tools"
FONT="Test Nerd Font"

# wsl_file_setup (setup_file): the home, the links an install puts in it and the Windows folder of every test of the
# file, $BATS_FILE_TMPDIR/<test number>, in one perl: a `mkdir` and an `ln` a test were a quarter of these files' time.
wsl_file_setup() {
  perl -e 'use strict; use File::Path "mkpath"; my ($file, $root, @tools) = @ARGV;
    open(my $f, "<", $file) or die "$file: $!"; my $n = grep { /^\@test / } <$f>;
    for my $d (map { "$root/$_" } 1 .. $n) {
      my $tools = join "/", $d, "home", ".claude/local-tools";
      mkpath([$tools, "$d/mnt/c/Program Files/Mozilla Firefox", "$d/known/claude-config"]);
      for (@tools) { m{([^/]+)$}; symlink($_, "$tools/$1") or die "$_: $!" }
    }' "$BATS_TEST_FILENAME" "$BATS_FILE_TMPDIR" $(wsl_links)
}
# the tools an install links on WSL, one a line; none on Windows Git Bash, where the tests that use them skip
wsl_links() {
  case "$OSTYPE" in msys*|cygwin*) return 0 ;; esac
  printf '%s\n' "$REPO"/local-tools/wsl/* "$REPO/local-tools/common/evsession.sh"
}

setup() { wsl_setup; }
wsl_setup() {
  W="$BATS_FILE_TMPDIR/$BATS_TEST_NUMBER"   # made by wsl_file_setup; a file without it needs the home alone
  [ -d "$W/home" ] || W="$BATS_TEST_TMPDIR"
  BATS_TEST_TMPDIR="$W" temp_home
  unset XDG_CACHE_HOME GAME_GUARD GAME_GUARD_PROCS GAME_GUARD_CMD GAME_DEFERRED_LOG TERM_OPEN_PROFILE WSL_DISTRO_NAME
  unset WSLENV WIN_HOME WIN_HOME_W WIN_LOCALAPPDATA WIN_PROGRAMFILES TMUX TMUX_PANE EVSHOW_TERMHWND CLAUDE_CODE_SESSION_ID
  export STUB_LOG="$BATS_TEST_TMPDIR/stub.log"
  : > "$STUB_LOG"
  T="$TEST_HOME/.claude/local-tools"
  DEFERRED="$TEST_HOME/.cache/claude-config/game-deferred.log"
  WT="$BATS_TEST_TMPDIR/windows-terminal.json"
}

# Put the stand-ins on PATH and act as a WSL machine, with the real tools linked where an install puts them.
as_wsl() {
  case "$OSTYPE" in msys*|cygwin*) skip "stand-in .exe scripts cannot run on Windows Git Bash" ;; esac
  # without the Windows folders WSL puts on PATH: a lookup of a missing firefox.exe in them took 0.1 s, and a real one
  # must never be found here
  local d path=""
  local IFS=:
  for d in $PATH; do case "$d" in /mnt/?/*) ;; *) path="$path:$d" ;; esac; done
  export PATH="$FX/bin$path" STUB_WSL=1 STUB_MNT="$W/mnt/c"
}

# winenv.sh already asked Windows on this machine (its answers are in its cache, as after the first call ever): for a
# test that is about something else. Asking takes seven stand-ins, 20 ms.
winenv_known() {
  export XDG_CACHE_HOME="$W/known"
  printf 'WIN_HOME_W=%q\nWIN_HOME=%q\nWIN_LOCALAPPDATA=%q\nWIN_PROGRAMFILES=%q\n' "C:\\$U\\Test User" \
    "$STUB_MNT/$U/Test User" "$STUB_MNT/$U/Test User/AppData/Local" "$STUB_MNT/Program Files" >"$W/known/claude-config/winenv"
}

# Replace one installed tool with a stand-in (its link points at the stand-in).
stand_in() { ln -sf "$FX/$1" "$T/$1"; }

fake_firefox() {
  FIREFOX="$STUB_MNT/Program Files/Mozilla Firefox/firefox.exe"
  cp "$FX/app.exe" "$FIREFOX"
  export WIN_PROGRAMFILES="$STUB_MNT/Program Files"
}

# Windows python ends lines with CR LF; the CR is dropped and the python exit status kept.
wt_profile() { python3 "$REPO/wsl/wt-profile.py" "$@" 2>&1 | tr -d '\r'; return "${PIPESTATUS[0]}"; }

# json <python expression over s> : evaluate it on the edited Windows Terminal file
json() { python3 -c 'import json,sys; s=json.load(open(sys.argv[1], encoding="utf-8")); p={x["guid"]: x for x in s["profiles"]["list"]}; print(eval(sys.argv[2]))' "$WT" "$1" | tr -d '\r'; }
