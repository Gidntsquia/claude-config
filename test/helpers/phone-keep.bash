# One Firefox for a test file's pictures on macOS (phone-bidi.py's PHONE_KEEP): a start cost about 6 s on the CI Mac,
# over half of each picture file's time. Elsewhere phone-shot.sh draws with Chromium and both functions do nothing.
#   setup_file() { phone_keep_start; }      teardown_file() { phone_keep_stop; }
# A test that needs its own Firefox (another scroll-bar setting, the start itself) unsets PHONE_KEEP.
phone_keep_start() {
  [ "$(uname -s)" = Darwin ] || return 0
  export PHONE_KEEP="$BATS_FILE_TMPDIR/phone-keep"
}

phone_keep_gone() { ! pgrep -f -- "$PHONE_KEEP/phone-ff-" >/dev/null; }

# stops the kept Firefox and fails when one of its processes is still there
phone_keep_stop() {
  [ -n "${PHONE_KEEP:-}" ] || return 0
  python3 "$REPO/local-tools/macos/phone-bidi.py" --stop "$PHONE_KEEP" >/dev/null 2>&1
  wait_until 5 phone_keep_gone && return 0
  echo "the kept Firefox of $PHONE_KEEP is still running" >&2
  return 1
}
