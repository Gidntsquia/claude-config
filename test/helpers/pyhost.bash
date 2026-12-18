# One long-lived Python for a test file (test/fixtures/pyhost/server.py), Linux only.
#   setup_file()    { pyhost_start; }
#   teardown_file() { pyhost_stop; }
# pyhost_start puts a `python3` stand-in first on PATH: it hands each call to the server, which runs it in a fork
# (about 3 ms in place of an interpreter start and its imports, 13 to 30 ms), and starts the real python3 for whatever the server
# does not take. Off Linux (no /proc) it changes nothing, and the tests start python3 as before.
pyhost_start() {
  [ -r /proc/self/cmdline ] && [ -x /bin/sh ] || return 0
  local real dir text
  real="$(command -v python3)" || return 0
  dir="$BATS_FILE_TMPDIR/pyhost"
  mkdir -p "$dir/bin"
  mkfifo "$dir/req" || return 0
  {
    echo '#!/bin/sh'
    echo "d='$dir'"
    echo "real='$real'"
    IFS= read -r -d '' text <<'SH' || printf '%s' "$text"   # no `cat` started
[ -f "$d/ready" ] || exec "$real" "$@"
echo $$ >"$d/req"
n=0
until [ -p "$d/r.$$" ]; do
  n=$((n + 1))
  [ "$n" -lt 20000 ] || {      # a slow answer is waited for; only a server that is gone hands the call to python3
    n=0; srv=
    read -r srv 2>/dev/null <"$d/ready" || :
    [ -n "$srv" ] && kill -0 "$srv" 2>/dev/null || exec "$real" "$@"
  }
done
read -r s <"$d/r.$$"
case "$s" in F|'') exec "$real" "$@" ;; esac
[ ! -s "$d/e.$$" ] || cat "$d/e.$$" >&2
[ ! -s "$d/o.$$" ] || cat "$d/o.$$"
exit "$s"
SH
  } >"$dir/bin/python3"
  chmod +x "$dir/bin/python3"
  # not waited for: the server takes 0.1 s to load its modules, and until its `ready` file is there the
  # stand-in starts the real python3
  without_bats_fds "$real" -I "$REPO/test/fixtures/pyhost/server.py" "$dir" \
    "$REPO/test/results/pyhost/${BATS_TEST_FILENAME##*/}" </dev/null >"$dir/log" 2>&1 &
  PYHOST_DIR="$dir"
  PATH="$dir/bin:$PATH"
  export PYHOST_DIR PATH
}

# The server also ends by itself within a second of its request fifo being removed (a file that never calls this).
pyhost_stop() {
  [ -n "${PYHOST_DIR:-}" ] || return 0
  local pid=
  read -r pid 2>/dev/null <"$PYHOST_DIR/ready" || :
  rm -f "$PYHOST_DIR/ready" "$PYHOST_DIR/req"
  [ -z "$pid" ] || kill "$pid" 2>/dev/null || :
}
