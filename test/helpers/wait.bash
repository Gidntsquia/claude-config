# wait_until <seconds> <command...>: run the command every 0.1 s until it succeeds (return 0) or the deadline
# passes (return 1). The only place a test may wait; the lint in test/run refuses `sleep` everywhere else.
wait_until() {
  local limit="$1" end n=0
  shift
  end=$(( SECONDS + limit ))   # bash's own clock: no `date` started ten times a second per waiting test
  while :; do
    "$@" >/dev/null 2>&1 && return 0
    [ "$SECONDS" -ge "$end" ] && return 1
    n=$((n + 1)); if [ "$n" -le 15 ]; then sleep 0.02; else sleep 0.1; fi   # most waits are over at once
  done
}
