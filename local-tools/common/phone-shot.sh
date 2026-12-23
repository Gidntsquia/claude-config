#!/bin/bash
# The evaluator's pictures of an item at phone size.
# Linux and WSL: Playwright's Chromium (phone-shot.mjs), else headless Firefox (first screen only, 1x). macOS: the installed
# Firefox, headless (phone-bidi.py). Settings: PLAYWRIGHT_DIR, PHONE_SETTLE_MS; for the Firefox of the fallback
# PHONE_FALLBACK_FIREFOX=<program> and PHONE_FF_WAIT=<seconds>, 60.

usage() {
  cat << 'HELP'
usage: phone-shot.sh [--desktop] <out-base> <kind> <source> [...]     a picture of one item at phone size; no window is opened
  url  <url>                      a web page or a running app
  html <file.html>
  md   <file.md>                  rendered; pictures it links by relative path show
  screens <file.md>               a file written as screens (plans/EVAL.md): one picture a screen (md2screens.py)
  text <file> [A-B]               plain text, log or source with line numbers; A-B = only these lines
  tmux <session> [--no-ansi]      what a tmux pane shows, its colours kept
  card <label> <title> <answer> [png|html|md|tmux <source>] [K/N]
                                  one card: the banner "<label> - K of N", the title, the answer in bold, then the
                                  content; content too tall for a phone screen goes on in further cards
  set  <label> <png>...           no picture: <out-base>.html, a page of those pictures at phone width;
                                  prints "page: <path>|<title>"
Writes <out-base>.png, or <out-base>-p1.png, -p2.png ... when the page is taller than a phone screen (780x1688), and
prints "png <path> WxH" for each. <out-base>.cuts.json: the page's height and where a picture of it may end.
What cannot be made is one line: "not screens: <why>", "not a card: <why>", "not a set: <why>",
"phone-shot.sh: no picture: <reason>"; exit 1.
--desktop: one picture <out-base>.png of the top of the page in a window of 1680x640 (21:8), no cuts.json.
HELP
}

set -euo pipefail

fail() {
  echo "$1"
  exit "${2:-1}"
}

make_set() {
  local label="$1" title picture
  shift
  [ $# -gt 0 ] || fail "not a set: no pictures named"
  for picture in "$@"; do
    [ -f "$picture" ] || fail "not a set: no picture file $picture"
  done
  title="$(python3 "$here/phone_page.py" set "$label" "$base.html" "$@")"
  echo "page: $(cd "$(dirname "$base")" && pwd)/${base##*/}.html|$title"
}

# exact_target <session, session:window.pane or %pane>: the same for tmux without its search by the start of a name
exact_target() {
  case "$1" in
    %*) echo "$1" ;;
    *:*) echo "=$1" ;;
    *) echo "=$1:" ;;
  esac
}

# page_of <kind> <source> [A-B|--no-ansi]: sets url to the page of one item
page_of() {
  local kind="$1" src="$2" option="${3:-}" target colours=(-e)
  case "$kind" in
    html | md | text)
      if [ ! -r "$src" ] || [ -d "$src" ]; then fail "phone-shot.sh: no picture: no file $src"; fi
      ;;
  esac
  url="file://$tmp/page.html"
  case "$kind" in
    url) url="$src" ;;
    html) url="$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().as_uri())' "$src")" ;;
    md) python3 "$here/phone_page.py" md "$src" > "$tmp/page.html" ;;
    text)
      python3 "$here/phone_page.py" text "$src" "$option" > "$tmp/page.html" ||
        fail "phone-shot.sh: no picture: $(cat "$tmp/page.html")"
      ;;
    screens) screens_page "$src" ;;
    tmux)
      target="$(exact_target "$src")"
      tmux has-session -t "$target" 2> /dev/null || fail "phone-shot.sh: no tmux session '$src'"
      [ "$option" != "--no-ansi" ] || colours=()
      tmux capture-pane ${colours[@]+"${colours[@]}"} -p -t "$target" |
        python3 "$here/phone_page.py" tmux "$src" > "$tmp/page.html"
      ;;
    *) fail "phone-shot.sh: unknown kind '$kind' (url|html|md|screens|card|set|text|tmux)" 2 ;;
  esac
}

# screens_page <md2screens.py arguments>: writes the page; where it cannot, the first line it printed is the reason
screens_page() {
  python3 "$here/md2screens.py" "$@" > "$tmp/page.html" || fail "$(head -n 1 "$tmp/page.html")"
}

# card_page <label> <title> <answer> [png|html|md|tmux <source>] [K/N]
card_page() {
  local label="$1" title="${2:-}" answer="${3:-}" kind="${4:-}" src="${5:-}" place="${6:-}" cuts="" pictures=()
  case "$kind" in
    [0-9]*/[0-9]*)
      place="$kind"
      kind=""
      ;;
  esac
  [ -n "$title" ] && [ -n "$answer" ] ||
    fail "phone-shot.sh: card needs <label> <title> <answer> [png|html|md|tmux <source>] [K/N]" 2
  case "$kind" in
    "") ;;
    png)
      [ -f "$src" ] || fail "not a card: no picture file $src"
      pictures=("$src")
      ;;
    html | md | tmux) draw_content "$kind" "$src" ;;
    *) fail "phone-shot.sh: unknown card content '$kind' (png|html|md|tmux)" 2 ;;
  esac
  screens_page --card "$label" "$title" "$answer" "$place" "$cuts" ${pictures[@]+"${pictures[@]}"}
  url="file://$tmp/page.html"
}

# draw_content <html|md|tmux> <source>: a card's content alone, as tall as it is; its parts, stacked, are cut again to the
# room a card has. Sets card_page's pictures and cuts.
draw_content() {
  local kind="$1" src="$2" word picture rest
  [ -n "$src" ] || fail "phone-shot.sh: card $kind needs a source" 2
  case "$kind $src" in
    "html http://"* | "html https://"* | "html file://"*) kind=url ;;
    tmux*) ;;
    *) [ -f "$src" ] || fail "not a card: no file $src" ;;
  esac
  page_of "$kind" "$src"
  shoot "$tmp/content" "$url" > "$tmp/content.out" || fail "$(cat "$tmp/content.out")"
  while read -r word picture rest; do
    [ "$word" != png ] || pictures+=("$picture")
  done < "$tmp/content.out"
  [ "${#pictures[@]}" -gt 0 ] || fail "phone-shot.sh: no picture: the content of the card was not drawn"
  [ ! -f "$tmp/content.cuts.json" ] || cuts="$tmp/content.cuts.json"
}

# shoot <out-base> <url>: the pictures of a page; prints "png <path> WxH" for each
shoot() {
  case "$OSTYPE" in
    darwin*) shoot_on_mac "$@" ;;
    *) shoot_with_playwright "$@" || shoot_with_firefox "$@" ;;
  esac
}

shoot_on_mac() {
  local tool="$here/phone-bidi.py"
  [ -f "$tool" ] || tool="$here/../macos/phone-bidi.py"
  if [ ! -f "$tool" ]; then
    echo "phone-shot.sh: no picture: phone-bidi.py is not installed (run ./install.sh)"
    return 1
  fi
  python3 -I "$tool" "$@"
}

shoot_with_playwright() {
  # a shell started without the profile has no nvm: the newest node it installed
  command -v node > /dev/null 2>&1 ||
    PATH="$(printf '%s\n' "$HOME"/.nvm/versions/node/*/bin | sort -V | tail -n 1):$PATH"
  if command -v node > /dev/null 2>&1 && node "$here/phone-shot.mjs" "$@"; then return 0; fi
  echo "phone-shot.sh: playwright screenshot failed; falling back to headless Firefox (1x, no split)" >&2
  return 1
}

shoot_with_firefox() {
  local out="$1.png" url="$2" firefox="${PHONE_FALLBACK_FIREFOX:-}" profile target limit=()
  if [ -z "$firefox" ]; then
    firefox="/mnt/c/Program Files/Mozilla Firefox/firefox.exe"
    [ -x "$firefox" ] || firefox="$(command -v firefox || true)"
  fi
  if [ -z "$firefox" ]; then
    echo "phone-shot.sh: no firefox for the fallback"
    return 1
  fi
  profile="$tmp/ffprofile"
  target="$out"
  mkdir -p "$profile"
  case "$firefox" in
    /mnt/*)
      use_windows_profile
      target="$(wslpath -w "$out")"
      [ "${url#file://}" = "$url" ] || url="$(windows_file_url "${url#file://}")"
      ;;
  esac
  ! command -v timeout > /dev/null 2>&1 || limit=(timeout "${PHONE_FF_WAIT:-60}")
  # Its own profile and no hand-over to a Firefox that is open: of two fallbacks at once on the default profile, one would
  # wait for ever.
  ${limit[@]+"${limit[@]}"} "$firefox" --headless --no-remote --profile "$profile" --screenshot "$target" \
    --window-size="${PHONE_WINDOW/x/,}" "$url" > "$tmp/firefox.log" 2>&1 || echo "phone-shot.sh: firefox ended with exit code $?" >&2
  if [ ! -s "$out" ]; then
    tail -n 3 "$tmp/firefox.log" >&2
    echo "phone-shot.sh: firefox fallback produced no file"
    return 1
  fi
  echo "png $out $(picture_size "$out")"
}

# windows_file_url <path as it stands in a file URL>: the URL for the same file in a Windows program
windows_file_url() {
  PYTHONPATH="$here" python3 -c '
import sys, urllib.parse
from file_page import file_url
print(file_url(urllib.parse.unquote(sys.argv[1])))' "$1"
}

# Sets profile to a folder in the Windows temp folder: files a Windows Firefox writes into a WSL folder can belong to another
# user there, and then the scratch folder cannot be removed.
use_windows_profile() {
  local cmd temp
  cmd="$(command -v cmd.exe || echo /mnt/c/Windows/System32/cmd.exe)"
  if temp="$(cd /mnt/c && "$cmd" /c 'echo %TEMP%' 2> /dev/null | tr -d '\r')" && temp="$(wslpath "$temp")" &&
    windows_profile="$(mktemp -d "$temp/phone-ff-XXXXXX")"; then
    profile="$windows_profile"
  else
    echo "phone-shot.sh: no Windows temp folder for Firefox's profile; it goes into $profile" >&2
  fi
  profile="$(wslpath -w "$profile")"
}

# picture_size <png>: prints its size as WxH
picture_size() {
  PYTHONPATH="$here" python3 -c 'import sys; from phone_screen import png_size; print("%dx%d" % png_size(sys.argv[1]))' "$1"
}

remove_scratch() {
  rm -rf "${tmp:?}"
  [ -n "$windows_profile" ] || return 0
  # Windows holds files of a Firefox that just ended for a moment longer
  local tries=0
  while [ "$tries" -lt 5 ]; do
    if rm -rf "${windows_profile:?}" 2> /dev/null; then return 0; fi
    tries=$((tries + 1))
    sleep 0.5
  done
  echo "phone-shot.sh: could not remove $windows_profile" >&2
}

# the window the page is drawn in, for every browser: phone-shot.mjs and phone-bidi.py read it too
export PHONE_WINDOW=390x844
if [ "${1:-}" = --desktop ]; then
  PHONE_WINDOW=1680x640
  shift
fi
if [ -z "${1:-}" ] || [ -z "${2:-}" ] || [ -z "${3:-}" ]; then
  usage
  exit 2
fi
base="$1"
kind="$2"
shift 2
here="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
mkdir -p "$(dirname "$base")"
if [ "$kind" = set ]; then
  make_set "$@"
  exit 0
fi
windows_profile=""
tmp="$(mktemp -d)"
trap remove_scratch EXIT
case "$kind" in
  card) card_page "$@" ;;
  *) page_of "$kind" "$@" ;;
esac
shoot "$base" "$url"
