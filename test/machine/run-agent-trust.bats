# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# bats file_tags=feature:run-agent
# Trust before every start: trust.py marks the start folder (its git root inside a repo) trusted in ~/.claude.json,
# so a new session never waits at the "Quick safety check" dialog; when it cannot, stderr says `trust not saved:
# <folder>` and the start goes on. The config is the temp home's (ra_setup writes `{}` there).
load ../helpers/common
load ../helpers/run-agent

setup() { ra_setup; CJ="$TEST_HOME/.claude.json"; }
teardown() { ra_teardown; }
setup_file() { ra_file_server; }
teardown_file() { ra_file_server_stop; }

# trusted <folder>: its entry in the temp home's config holds hasTrustDialogAccepted: true
trusted() {
  python3 -c 'import json, sys; d = json.load(open(sys.argv[1])); assert d["projects"][sys.argv[2]]["hasTrustDialogAccepted"] is True, d' "$CJ" "$1"
}
# stamp <file>: content hash, inode and mtime, which change on any rewrite
stamp() { python3 -c 'import hashlib, os, sys; p = sys.argv[1]; s = os.stat(p); print(hashlib.sha256(open(p, "rb").read()).hexdigest(), s.st_ino, s.st_mtime_ns)' "$1"; }
# lose <n> <folder>: trust.py with its first <n> writes lost (after each rename the file is put back as it was, as
# a running claude saving its own copy would do); prints writes=<count>
lose() {
  python3 - "$RA_SRC" "$CJ" "$1" "$2" <<'EOF'
import os, sys
sys.path.insert(0, sys.argv[1])
import trust
path, n, folder = sys.argv[2], int(sys.argv[3]), sys.argv[4]
before = open(path).read()
real, count = os.replace, [0]
def replace(src, dst):
    real(src, dst)
    count[0] += 1
    if count[0] <= n:
        with open(dst, "w") as f:
            f.write(before)
trust.os.replace = replace
rc = trust.main([folder])
print("writes=%d" % count[0], flush=True)
sys.exit(rc)
EOF
}

# R1, R3: git root inside a repo, the folder itself outside one; every other key and the indent kept
@test "trust.py marks a repo's root, or a folder outside a repo, and keeps every other key" {
  printf '{\n  "numStartups": 7,\n  "projects": {\n    "/elsewhere": {\n      "allowedTools": [],\n      "hasTrustDialogAccepted": false\n    }\n  },\n  "userID": "x"\n}\n' > "$CJ"
  run python3 "$RA_SRC/trust.py" "$T/repo/sub"
  assert_success
  assert_output ""
  trusted "$T/repo"
  run python3 "$RA_SRC/trust.py" "$T/sibling"
  assert_success
  trusted "$T/sibling"
  python3 -c 'import json, sys
d = json.load(open(sys.argv[1]))
assert d["numStartups"] == 7 and d["userID"] == "x", d
assert d["projects"]["/elsewhere"] == {"allowedTools": [], "hasTrustDialogAccepted": False}, d
assert sorted(d["projects"]) == sorted(["/elsewhere", sys.argv[2] + "/repo", sys.argv[2] + "/sibling"]), d' "$CJ" "$T"
  assert_equal "$(sed -n 2p "$CJ")" '  "numStartups": 7,'
  assert_equal "$(ls -A "$TEST_HOME" | grep -c '^\.claude\.json\.')" 0
}

# R3: a config kept as a link (dotfiles) is written at its target, so the rename does not replace the link
@test "a .claude.json that is a link stays a link and its target gets the key" {
  mkdir -p "$T/dotfiles"
  printf '{\n  "userID": "x"\n}\n' > "$T/dotfiles/claude.json"
  rm -f "$CJ"
  ln -s "$T/dotfiles/claude.json" "$CJ"
  run python3 "$RA_SRC/trust.py" "$T/sibling"
  assert_success
  [ -L "$CJ" ]
  assert_equal "$(readlink "$CJ")" "$T/dotfiles/claude.json"
  trusted "$T/sibling"
  assert_equal "$(ls -A "$T/dotfiles" "$TEST_HOME" | grep -c '^\.claude\.json\.')" 0
}

# R4: an entry already true
@test "an entry already true leaves .claude.json untouched" {
  printf '{"projects": {"%s": {"hasTrustDialogAccepted": true}}}' "$T/repo" > "$CJ"
  local before; before="$(stamp "$CJ")"
  run python3 "$RA_SRC/trust.py" "$T/repo/sub"
  assert_success
  assert_output ""
  assert_equal "$(stamp "$CJ")" "$before"
}

# R4: invalid JSON and a missing file: no write, the message, exit 1
@test "an invalid or missing .claude.json is not written and stderr says trust not saved" {
  printf '{"projects": {' > "$CJ"
  local before; before="$(stamp "$CJ")"
  run python3 "$RA_SRC/trust.py" "$T/sibling"
  assert_failure 1
  assert_output "trust not saved: $T/sibling"
  assert_equal "$(stamp "$CJ")" "$before"
  echo "case: missing"
  rm "$CJ"
  run python3 "$RA_SRC/trust.py" "$T/repo/sub"
  assert_failure 1
  assert_output "trust not saved: $T/repo"
  assert_file_not_exist "$CJ"
}

# R3: the read-back
@test "a write that is lost is made once more; lost twice, stderr says trust not saved" {
  printf '{"projects": {}}\n' > "$CJ"
  run lose 1 "$T/sibling"
  assert_success
  assert_output "writes=2"
  trusted "$T/sibling"
  echo "case: lost twice"
  printf '{"projects": {}}\n' > "$CJ"
  run lose 2 "$T/sibling"
  assert_failure 1
  assert_line "trust not saved: $T/sibling"
  assert_line "writes=2"
  no trusted "$T/sibling"
}

# R1, R2: the start in the calling pane (run-agent.sh before its respawn)
@test "a start in the calling pane marks the repo's root trusted before claude runs" {
  ra_tmux_setup; : > "$RA_OUT"
  # a fake claude that first notes whether the repo's entry was already true when it started
  cat > "$T/bin/claude" <<EOF
#!/usr/bin/env bash
python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["projects"].get(sys.argv[2], {}).get("hasTrustDialogAccepted"))' "$CJ" "$T/repo" > "$T/at-start" 2>&1
exec "$RA_FIX/claude-record" "\$@"
EOF
  chmod +x "$T/bin/claude"
  no trusted "$T/repo"
  keys "'$S' planner 'x' 2> '$T/err'"
  claude_ran '^subenv='
  fhas "$RA_OUT" "^pwd=$T/repo/sub\$"
  assert_equal "$(cat "$T/at-start")" "True"
  trusted "$T/repo"
  assert_equal "$(cat "$T/err")" ""
}

# R4: the start goes on without the config
@test "with no .claude.json the start goes on and stderr says trust not saved" {
  ra_tmux_setup; : > "$RA_OUT"
  rm "$CJ"
  keys "'$S' planner 'x' --cwd '$T/sibling' 2> '$T/err'"
  claude_ran '^subenv='
  fhas "$RA_OUT" "^pwd=$T/sibling\$"
  assert_equal "$(cat "$T/err")" "trust not saved: $T/sibling"
  assert_file_not_exist "$CJ"
}

# R2: a new window (open_target)
@test "a launch into a new window marks its folder trusted" {
  ra_tmux_setup; : > "$RA_OUT"
  keys "'$S' planner 'x' --cwd '$T/sibling' --target window > '$T/out' 2>&1"
  claude_ran '^subenv='
  fhas "$RA_OUT" "^pwd=$T/sibling\$"
  trusted "$T/sibling"
}

# R2: a scheduled run (runner.sh) marks the folder when it fires, not when it is scheduled
@test "a scheduled run marks its folder trusted when it fires" {
  ra_tmux_setup; : > "$RA_OUT"
  keys "'$S' planner 'x' --cwd '$T/my project' --at $(( $(date +%s) + 600 )) --at-text 'in 10m' > '$T/sched.out' 2>&1"
  ra_id "$T/sched.out"
  no trusted "$T/my project"
  fire_now "$ID"
  claude_ran '^subenv='
  fhas "$RA_OUT" "^pwd=$T/my project\$"
  trusted "$T/my project"
}

# R2: the confirm session (launch.py, before it respawns the pane)
@test "the confirm session marks the folder it starts in trusted" {
  ra_tmux_setup; : > "$RA_OUT"
  keys "cd '$T/my project' && '$S' --relaunch 'planner \"x\" confirm' > '$T/out' 2>&1"
  claude_ran '^arg=haiku$'
  fhas "$RA_OUT" "^pwd=$T/my project\$"
  trusted "$T/my project"
}
