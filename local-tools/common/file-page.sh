#!/bin/bash
# One HTML page of a file, for Firefox: file_page.py says what it holds. This part finds the folder the page goes to.

usage() {
  cat << 'HELP'
usage: file-page.sh <path> [A-B]     builds a page of a file and prints "page: <html path>|<title>"; nothing is opened
  .md             rendered; other files as text with line numbers
  A-B             only these lines, under their real numbers (a .md as text too)
  over 2 MB       the last 5000 lines (FILE_PAGE_MAX_BYTES and FILE_PAGE_TAIL change the two)
The page is written to FILE_PAGE_DIR, else to pages/ in this session's state folder (evsession.sh).
Failure is one line "not built: <reason>", exit 1.
HELP
}

here="$(exec readlink -f "${BASH_SOURCE[0]}")"
here="${here%/*}"
[ $# -ge 1 ] && [ $# -le 2 ] && [ -n "$1" ] || {
  usage >&2
  exit 2
}
. "$here/evsession.sh"
pages="${FILE_PAGE_DIR:-}"
if [ -z "$pages" ]; then
  state=$(ev_state_dir create) || {
    echo "not built: no session state dir (set EVSHOW_STATE or FILE_PAGE_DIR)"
    exit 1
  }
  pages="$state/pages"
fi
mkdir -p "$pages" 2> /dev/null || {
  echo "not built: cannot write to $pages"
  exit 1
}
TZ="$EASTERN" exec python3 -I "$here/file_page.py" "$pages" "$1" "${2:-}"
