# Line-by-line matching of $output. bats-assert's `--regexp` matches the output as one string (^ and $ are its
# ends), so a pattern about one line goes through these.
# In bash: the same extended expressions as `grep -E`, which is two process starts (5 ms).
a_line_matches() {
  local line re="$1"
  while IFS= read -r line; do [[ $line =~ $re ]] && return 0; done <<<"${output:-}"
  return 1
}
assert_a_line_matches() {
  a_line_matches "$1" && return 0
  printf '%s\n' "-- no output line matches: $1 --" "output:" "${output:-}" >&2; return 1
}
refute_a_line_matches() {
  a_line_matches "$1" || return 0
  printf '%s\n' "-- an output line matches: $1 --" "output:" "${output:-}" >&2; return 1
}
# shows <file>: its text as $output, as `run cat <file>` gives it, without the start of a `cat` (3 ms)
shows() { status=0; output="$(<"$1")" || status=$?; }
