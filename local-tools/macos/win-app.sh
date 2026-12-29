#!/bin/bash
# macOS opener of the evaluator, with the command line, output lines and exit codes of the WSL win-app.sh. `--hidden` puts
# nothing on screen: it records the item, and `win.sh show` opens it when the user has answered. What can be recorded: a page
# file-page.sh built, a .html file or a URL. Without `--hidden` (the evaluator always gives it) the target opens at once.

usage() {
  cat << 'HELP'
usage: win-app.sh [--path] [--hidden --title t] firefox [args...]
  --hidden --title "<t>" firefox [-new-window] "<abs path or url>"
                  "hidden: <id> 0 0 <t> (deferred)", or exit 1 "not hidden: <cause>"
  --path firefox  the Firefox binary a show starts, or `open` when Firefox.app is absent
  firefox <args>  opens them with `open`
HELP
}

here="$(exec readlink -f "${BASH_SOURCE[0]}")"
. "${here%/*}/maclib.sh"

# absolute_file <path>: the path from the root, with ~ as the home folder; 1 = no such file
absolute_file() {
  local file=$1
  case "$file" in
    \~/*) file="$HOME/${file#\~/}" ;;
  esac
  [ -e "$file" ] || return 1
  file="${file%/}"
  echo "$(cd "${file%/*}/" && pwd)/${file##*/}"
}

# record_hidden <title> <target>
record_hidden() {
  local title=$1 target=$2 kind=web file line
  [ -n "$title" ] || {
    echo "not hidden: --title is required (the item is found by it)"
    exit 2
  }
  [ -n "$target" ] || {
    echo "not hidden: no path or url given"
    exit 2
  }
  use_mac_state || {
    echo "not hidden: no session state dir (set EVSHOW_STATE)"
    exit 1
  }
  case "$target" in
    /* | \~/* | ./* | ../*)
      file=$(absolute_file "$target") || {
        echo "not hidden: no such file: $target"
        exit 1
      }
      target=$file
      if [ -s "$target.src" ]; then kind="file"; fi # a page file-page.sh built
      ;;
  esac
  line="hidden: $(item_new "$kind" "$title" "$target") 0 0 $title (deferred)"
  clock
  echo "$NOW $line" >> "$STATE/hidden"
  echo "$line"
}

print_path="" hidden="" title=""
while [ $# -gt 0 ]; do
  case "$1" in
    --path) print_path=1 ;;
    --hidden) hidden=1 ;;
    --title)
      title="${2:-}"
      [ $# -gt 1 ] && shift
      ;;
    *) break ;;
  esac
  shift
done
app="${1:-}"
[ $# -gt 0 ] && shift
case "$app" in
  firefox) ;;
  "")
    usage >&2
    exit 2
    ;;
  code)
    echo 'not opened: VS Code is retired; use file-page.sh "<path>"'
    exit 2
    ;;
  *)
    echo "win-app.sh: unknown app $app (firefox)" >&2
    exit 2
    ;;
esac
if [ -n "$print_path" ]; then
  if [ -x "$FF_BIN" ]; then echo "$FF_BIN"; else echo open; fi
  exit
fi

target=""
for argument in "$@"; do
  case "$argument" in
    -*) ;;
    *) target="$argument" ;;
  esac
done
[ -n "$hidden" ] || exec "$OPEN_BIN" ${target:+"$target"}
record_hidden "$title" "$target"
