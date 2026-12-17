# Moved here from test/quick/run-agent-handoff.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# bats file_tags=feature:run-agent
# --handoff: stop at the usage limit with a note, a WIP commit and a scheduled relaunch.
load ../helpers/common
load ../helpers/run-agent

setup() {
  ra_setup; ra_tmux_setup
  H="$T/handoff"
  mkdir -p "$H"
  git -C "$H" init -q
  git -C "$H" commit -q --allow-empty -m init
  printf 'plans/\n' > "$H/.gitignore"
  echo a > "$H/a.txt"
  git -C "$H" add .gitignore a.txt                 # the handoff commits tracked changes only: a.txt is tracked,
  git -C "$H" commit -q -m source                  # then edited
  echo more >> "$H/a.txt"
  export TMUX="$(TM display -p '#{socket_path}'),0,0" TMUX_PANE="$(TM display -p -t t '#{pane_id}')"
  usage_at $(( $(date +%s) + 120 ))
}
teardown() { ra_teardown; }
setup_file() { ra_file_server; }
teardown_file() { ra_file_server_stop; }

# handoff <stdin text> <run-agent arguments...>: run it from the folder $H; sets status and output
handoff() {
  local in="$1"; shift
  printf '%b' "$in" > "$T/stdin"
  cd "$H" || return 1
  run ra --handoff "$@" < "$T/stdin"
}
NOT_IN_TMUX="Relaunch: not scheduled — not in tmux; run /run-agent worker after window to schedule it by hand"
full() { handoff 'Done: x\nIn progress: y\nNext: z\n' worker "." -- --model haiku; }

# old: handoff: empty stdin -> heading + Uncommitted + Relaunch only
@test "handoff with no text on a clean tree writes only heading, dirty line and relaunch" {
  git -C "$H" add -A
  git -C "$H" commit -q -m clean
  handoff '' worker
  assert_success
  assert_equal "$(line 2 "$output")" "Commit: nothing to commit"
  local n; n="$(tail -n 4 "$H/plans/WORKER_NOTES.md")"
  has "$(line 1 "$n")" "^## Stopped at usage limit — .* ET\$"
  assert_equal "$(line 2 "$n")" "Uncommitted/dirty: none"
  assert_equal "$(line 3 "$n")" "Left uncommitted (new files): none"
  has "$(line 4 "$n")" "^Relaunch: .* ET (job #[0-9]*)\$"
}

# old: handoff: 3 at once: the three writers were not held together | handoff: 3 at once in one frozen instant -> 3 distinct job ids, each job its own lane's folder
# bats test_tags=escape:4
@test "three handoffs at the same instant get three job ids, each for its own folder" {
  usage_at $(( $(date +%s) + 600 ))
  local frozen i id ids="" own=0
  frozen=$(date +%s)
  mkdir -p "$T/sync/seen"
  mkfifo "$T/sync/go"
  for i in 1 2 3; do
    mkdir -p "$T/lane$i"; git -C "$T/lane$i" init -q; git -C "$T/lane$i" commit -q --allow-empty -m init
  done
  for i in 1 2 3; do
    ( cd "$T/lane$i" && printf 'Next: lane %s\n' "$i" | PYTHONPATH="$RA_FIX/sync" RA_SYNC_DIR="$T/sync/seen" RA_SYNC_GO="$T/sync/go" RUN_AGENT_NOW="$frozen" ra --handoff worker "lane $i" > "$T/lane$i.out" 2>&1 ) 3>&- &
  done
  wait
  assert_equal "$(ls "$T/sync/seen" | wc -l)" 3
  for i in 1 2 3; do
    id="$(sed -n 's/^Relaunch: .* ET (job #\([0-9]*\))$/\1/p' "$T/lane$i.out")"
    [ -n "$id" ] || { cat "$T/lane$i.out"; return 1; }
    assert_equal "$(jget "$id" cwd)" "$T/lane$i"
    ids="$ids$id
"
  done
  assert_equal "$(printf '%s' "$ids" | sort -u | wc -l)" 3
  assert_equal "$(ra --jobs | grep -c '^#')" 3
}

# old: handoff: prints Note / Commit / Relaunch
@test "handoff prints the note, the commit and the relaunch" {
  full
  assert_success
  assert_equal "$(line 1 "$output")" "Note: plans/WORKER_NOTES.md"
  has "$(line 2 "$output")" "^Commit: [0-9a-f]* WIP: stopped at usage limit — y\$"
  has "$(line 3 "$output")" "^Relaunch: .* ET (job #[0-9]*)\$"
}

# old: handoff: note section (heading with time, stdin, Uncommitted, Relaunch)
@test "the handoff note has a timed heading, the text given, the dirty files and the relaunch" {
  full
  local n; n="$(tail -n 7 "$H/plans/WORKER_NOTES.md")"
  has "$(line 1 "$n")" "^## Stopped at usage limit — 20[0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9]*:[0-9][0-9] [AP]M ET\$"
  assert_equal "$(printf '%s\n' "$n" | sed -n 2,4p)" "$(printf 'Done: x\nIn progress: y\nNext: z')"
  assert_equal "$(line 5 "$n")" "Uncommitted/dirty: a.txt"
  assert_equal "$(line 6 "$n")" "Left uncommitted (new files): none"
  has "$(line 7 "$n")" "^Relaunch: .* ET (job #[0-9]*)\$"
}

# old: handoff: WIP commit, tree clean, plans/ not committed
@test "handoff commits the work and leaves a clean tree without plans/" {
  full
  assert_equal "$(git -C "$H" log -1 --format=%s)" "WIP: stopped at usage limit — y"
  assert_equal "$(git -C "$H" status --porcelain)" ""
  assert_equal "$(git -C "$H" show --name-only --format= HEAD)" "a.txt"
  assert_equal "$(git -C "$H" log -1 --format=%b | head -n 1)" "y"
  has "$(git -C "$H" log -1 --format=%b)" "^Co-Authored-By: Claude <noreply@anthropic.com>\$"
  assert_equal "$(git -C "$H" ls-files plans)" ""
}

# old: handoff: --jobs lists the relaunch
@test "the handoff relaunch is listed by --jobs" {
  full
  has "$(ra --jobs)" '^#[0-9]*  claude --agent worker "." --model haiku --name "worker: handoff (haiku)"  at .* ET live (after window, in 2m)  \[sleeping (pid [0-9]*)\]$'
}

# old: handoff: outside tmux -> exit 0, note + commit, not-scheduled Relaunch
@test "handoff outside tmux still writes note and commit and says nothing was scheduled" {
  unset TMUX TMUX_PANE
  handoff 'Done: x\nIn progress:\n- half of b\nNext: z\n' worker
  assert_success
  assert_equal "$(line 3 "$output")" "$NOT_IN_TMUX"
  assert_equal "$(git -C "$H" log -1 --format=%s)" "WIP: stopped at usage limit — half of b"
  assert_equal "$(tail -n 1 "$H/plans/WORKER_NOTES.md")" "$NOT_IN_TMUX"
  # old: handoff: not-in-tmux fallback scheduled nothing
  assert_equal "$(ra --jobs)" "no scheduled runs"
}

# old: handoff: API without a reset -> scheduled at now + 5 h, note + commit
@test "handoff with no reset from the API still schedules, notes and commits" {
  echo '{}' > "$T/empty.json"
  RUN_AGENT_USAGE_FILE="$T/empty.json" handoff 'In progress: c\n' worker
  assert_success
  has "$(line 3 "$output")" "^Relaunch: .* ET (job #[0-9]*)\$"
  assert_equal "$(git -C "$H" log -1 --format=%s)" "WIP: stopped at usage limit — c"
}

# old: handoff: non-git dir -> Commit: no git. The handoff sets up nothing: no git init, no exclude file (the worker
# makes the repo and its .gitignore at its start)
@test "handoff outside a git repository makes no repo: it writes the note and prints Commit: no git" {
  H="$T/nogit"; mkdir -p "$H"
  echo work > "$H/app.txt"
  handoff 'Next: z\n' worker "." -- --model opus
  echo "# handoff, no repo: $(line 2 "$output") | .git=$(ls -d "$H/.git" 2>/dev/null || echo none)" >&3
  assert_success
  assert_equal "$(line 1 "$output")" "Note: plans/WORKER_NOTES.md"
  assert_equal "$(line 2 "$output")" "Commit: no git (the worker makes the repo at its start)"
  has "$(line 3 "$output")" '^Relaunch: .* ET (job #[0-9]*)$'
  assert_file_not_exist "$H/.git"
  fhas "$H/plans/WORKER_NOTES.md" "^Next: z\$"
  fhas "$H/plans/WORKER_NOTES.md" "^Left uncommitted (new files): all files (no git repository)\$"
  local id; id="$(sed -n 's/^Relaunch: .*(job #\([0-9]*\))$/\1/p' <<<"$output")"
  has "$(jget "$id" shown)" '--name "worker: nogit (opus)"$'
}

# A repo shaped like slay-the-spire-advisor at its first handoff (a5df38d): source committed, a .gitignore with no
# build folders, build output and one new source file on disk. The commit takes the tracked edit and nothing new.
@test "handoff in a repo with build output commits the tracked edit only and names the new files it left" {
  mkdir -p "$H/src/App/bin/Release" "$H/src/App/obj" "$H/dist"
  echo code > "$H/src/App/Program.cs"
  git -C "$H" add src/App/Program.cs; git -C "$H" commit -q -m app
  local before; before="$(git -C "$H" ls-files | sort)"
  echo dll > "$H/src/App/bin/Release/App.dll"
  echo '{}' > "$H/src/App/obj/x.json"
  echo exe > "$H/dist/App.exe"
  echo new > "$H/src/App/New.cs"
  full
  echo "# handoff, build output: $(line 2 "$output")" >&3
  echo "# handoff, build output, note: $(grep '^Left uncommitted' "$H/plans/WORKER_NOTES.md")" >&3
  echo "# handoff, build output, commit: $(git -C "$H" show --name-status --format= HEAD | tr '\t\n' '  ')" >&3
  assert_success
  has "$(line 2 "$output")" '^Commit: [0-9a-f]* WIP: stopped at usage limit — y — left uncommitted: dist/, src/App/New.cs, src/App/bin/, src/App/obj/$'
  # 0 new files: the tracked set is what it was, and the commit holds the one edit
  assert_equal "$(git -C "$H" ls-files | sort)" "$before"
  assert_equal "$(git -C "$H" show --name-status --format= HEAD)" "M	a.txt"
  assert_equal "$(git -C "$H" show --diff-filter=A --name-only --format= HEAD | grep -c . || true)" "0"
  # the files are still on disk, untracked, and the note names every one
  assert_file_exist "$H/src/App/bin/Release/App.dll"
  assert_file_exist "$H/dist/App.exe"
  assert_equal "$(git -C "$H" status --porcelain | LC_ALL=C sort)" "$(printf '?? dist/\n?? src/App/New.cs\n?? src/App/bin/\n?? src/App/obj/')"
  fhas "$H/plans/WORKER_NOTES.md" '^Left uncommitted (new files): dist/, src/App/New.cs, src/App/bin/, src/App/obj/$'
  if grep -q 'node_modules\|plans/' "$H/.git/info/exclude" 2>/dev/null; then echo "the handoff wrote .git/info/exclude"; return 1; fi
}

@test "handoff with new files and no tracked change commits nothing and names them" {
  git -C "$H" checkout -q -- a.txt
  local i; for i in 01 02 03 04 05 06 07 08 09 10 11 12 13; do echo x > "$H/n$i.txt"; done
  local head; head="$(git -C "$H" rev-parse HEAD)"
  full
  echo "# handoff, 13 new files: $(line 2 "$output")" >&3
  assert_equal "$(line 2 "$output")" "Commit: nothing to commit — left uncommitted: n01.txt, n02.txt, n03.txt, n04.txt, n05.txt, n06.txt, n07.txt, n08.txt, n09.txt, n10.txt, and 3 more"
  assert_equal "$(git -C "$H" rev-parse HEAD)" "$head"
  fhas "$H/plans/WORKER_NOTES.md" '^Left uncommitted (new files): n01.txt, .*, n12.txt, n13.txt$'
}

@test "a 250-character In-progress line gives a commit title of at most 72 characters, whole in the body" {
  local long; long="$(python3 -c 'print(("the parser rewrite é " * 12)[:249] + "x")')"   # no space at the end: git strips it
  assert_equal "$(python3 -c 'import sys; print(len(sys.argv[1]))' "$long")" 250
  handoff "Done: x\nIn progress: $long\nNext: z\n" worker
  assert_success
  local title len; title="$(git -C "$H" log -1 --format=%s)"
  len="$(python3 -c 'import sys; print(len(sys.argv[1]))' "$title")"
  echo "# handoff, 250-character In-progress line: title is $len characters: $title" >&3
  assert_equal "$len" 72
  has "$title" '^WIP: stopped at usage limit — the parser rewrite .*…$'
  assert_equal "$(git -C "$H" log -1 --format=%b | head -n 1)" "$long"
  has "$(line 2 "$output")" "^Commit: [0-9a-f]* ${title}\$"
  # a short line is kept whole
  echo again >> "$H/a.txt"
  handoff 'In progress: short\n' worker
  assert_equal "$(git -C "$H" log -1 --format=%s)" "WIP: stopped at usage limit — short"
}

@test "a handoff keeps plans/ out of the commit even when git does not ignore it" {
  rm "$H/.gitignore"
  full
  assert_success
  assert_equal "$(git -C "$H" ls-files a.txt)" "a.txt"
  assert_equal "$(git -C "$H" ls-files plans)" ""
  assert_file_exist "$H/plans/WORKER_NOTES.md"
}
