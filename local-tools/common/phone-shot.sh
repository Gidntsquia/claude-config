#!/bin/bash
# Phone path of the evaluator: render one item to PNG(s) for the Read tool (no window is opened).
#   phone-shot.sh <out-base> url  <url>                 a web page or running app
#   phone-shot.sh <out-base> html <file.html>           an HTML file
#   phone-shot.sh <out-base> md   <file.md>             markdown rendered to HTML (headings, lists, tables, code, emphasis,
#                                                       pictures linked by relative path)
#   phone-shot.sh <out-base> screens <file.md>          a file written as screens (plans/EVAL.md): one picture per screen,
#                                                       banner, title and Answer on each (md2screens.py; else one line
#                                                       `not screens: <why>`, exit 1)
#   phone-shot.sh <out-base> card <label> <title> <answer> [png|html|md|tmux <source>] [K/N]
#                                                       one card in the look of a screen: banner "<label> - k of n", the
#                                                       title, a bold Answer line of one sentence, then the content (a PNG
#                                                       picture, an HTML file or URL, a markdown file, a tmux pane you
#                                                       created; none = the Answer alone). Content too tall for one phone
#                                                       screen goes on in further cards with the same banner. K/N = this
#                                                       card's place in a set, shown in the banner. `not a card: <why>`, exit 1.
#   phone-shot.sh <out-base> set <label> <png>...       no picture: writes <out-base>.html, one page holding those pictures in
#                                                       order at phone width, for a desk window; prints
#                                                       `page: <html path>|<title>` (title = <label> cs-<6 random characters>,
#                                                       the page's <title>, so one window matches it). `not a set: <why>`, exit 1.
#   phone-shot.sh <out-base> text <file> [A-B]          plain text / log / source with line numbers (optional line range)
#   phone-shot.sh <out-base> tmux <session> [--no-ansi] a tmux pane you created: capture-pane -e, ANSI colours kept
# Output: <out-base>.png, as tall as the content (or <out-base>-pN.png parts, each at most one phone screen, 780x1688,
# ending between text lines, table rows and pictures); prints "png <path> WxH" per part. <out-base>.cuts.json holds the
# page's height and the places a picture of it may end (css px, measured in the page by phone-cuts.js).
# WSL/Linux: Playwright Chromium (390 css px, 2x) via phone-shot.mjs; if node/playwright is missing it says so and falls back to
# headless Firefox (--screenshot, window 390x844, 1x, first screen only; a scratch profile of its own, ended after
# PHONE_FF_WAIT seconds, 60; PHONE_FALLBACK_FIREFOX=<program> names the Firefox).
# macOS: the installed Firefox only, headless, over WebDriver BiDi (phone-bidi.py: 390 css px, 2x, the whole page, the same
# parts and `png` lines). No picture: ONE line `phone-shot.sh: no picture: <reason>`, exit 1, no file left.
set -e
base="$1"; kind="$2"; src="$3"; arg4="$4"
[ -n "$base" ] && [ -n "$kind" ] && [ -n "$src" ] || { sed -n 2,25p "$0"; exit 2; }
if [ -L "$0" ]; then here="$(readlink -f "$0")"; here="${here%/*}"; else here="$(CDPATH= cd "${0%/*}" && pwd -P)"; fi
case "$base" in */*) basedir="${base%/*}" ;; *) basedir=. ;; esac
[ -d "${basedir:-/}" ] || mkdir -p "$basedir"
if [ "$kind" = set ]; then
  shift 3
  [ $# -gt 0 ] || { echo "not a set: no pictures named"; exit 1; }
  for f in "$@"; do [ -f "$f" ] || { echo "not a set: no picture file $f"; exit 1; }; done
  title="$src cs-$(python3 -c 'import secrets, string; print("".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(6)))')"
  python3 - "$base.html" "$title" "$@" <<'PY'
import html, os, sys
out, title, pics = sys.argv[1], sys.argv[2], sys.argv[3:]
# 390 px wide: the width the pictures were drawn for, so text on them is the size it has on a phone; paths relative to
# the page, because a browser on another system (Windows Firefox under WSL) cannot follow this system's absolute paths
imgs = "".join('<img src="%s" alt="card %d of %d">' % (html.escape(os.path.relpath(p, os.path.dirname(os.path.abspath(out))), quote=True), i, len(pics)) for i, p in enumerate(pics, 1))
open(out, "w", encoding="utf-8").write(
    '<!doctype html><meta charset="utf-8"><title>%s</title><style>body{margin:0;background:#888}'
    'img{display:block;width:390px;margin:12px auto;box-shadow:0 0 6px #333}</style>%s\n' % (html.escape(title), imgs))
PY
  echo "page: $(cd "${basedir:-/}" && pwd)/${base##*/}.html|$title"
  exit 0
fi
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
esc() { python3 -c 'import html,sys; sys.stdout.write(html.escape(sys.stdin.read()))'; }
wrap() {  # wrap <title> <body-html-file> -> $tmp/page.html
  { printf '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>%s</title>%s' "$(printf %s "$1" | esc)" "${basehref:-}"
    printf '<style>body{margin:12px;font:15px/1.45 system-ui,sans-serif;color:#111;background:#fff;word-wrap:break-word}pre{font:12px/1.35 ui-monospace,Menlo,monospace;white-space:pre-wrap;word-break:break-all;margin:0}pre.term{background:#111;color:#ddd;padding:8px;border-radius:6px}h1,h2,h3{line-height:1.2}img{max-width:100%%}p.pic{margin:0 -12px}p.pic img{display:block;width:100%%}table{border-collapse:collapse}h1{font-size:22px}h2{font-size:18px}h3{font-size:16px}table{width:100%%;table-layout:auto;font-size:11px;line-height:1.3;overflow-wrap:anywhere}td,th{border:1px solid #bbb;padding:2px 4px;vertical-align:top}th{background:#eee;text-align:left}code{font:12px ui-monospace,Menlo,monospace;background:#f3f3f3;padding:0 3px}pre code{background:none;padding:0}pre.code{background:#f3f3f3;padding:6px;border-radius:4px}blockquote{margin:0 0 0 8px;padding-left:8px;border-left:3px solid #ccc;color:#444}</style></head><body>'
    cat "$2"; printf '</body></html>'; } > "$tmp/page.html"
}
# shoot <out-base> <url>: the picture(s) of a page; prints "png <path> WxH" per part
shoot() {
  local base="$1" url="$2" bidi rc FF out
  if case "$OSTYPE" in darwin*) true ;; *) false ;; esac; then
    bidi="$here/phone-bidi.py"; [ -f "$bidi" ] || bidi="$here/../macos/phone-bidi.py"
    [ -f "$bidi" ] || { echo "phone-shot.sh: no picture: phone-bidi.py is not installed (run ./install.sh)"; return 1; }
    rc=0; python3 -I "$bidi" "$base" "$url" || rc=$?
    return "$rc"
  fi
  # node: the newest nvm install if the shell has no node on PATH
  command -v node >/dev/null 2>&1 || PATH="$(printf '%s\n' "$HOME"/.nvm/versions/node/*/bin | sort -V | tail -n 1):$PATH"
  if command -v node >/dev/null 2>&1 && node "$here/phone-shot.mjs" "$base" "$url"; then return 0; fi
  echo "phone-shot.sh: playwright screenshot failed; falling back to headless Firefox (1x, no split)" >&2
  FF="${PHONE_FALLBACK_FIREFOX:-}"
  if [ -z "$FF" ]; then
    FF=/mnt/c/Program\ Files/Mozilla\ Firefox/firefox.exe
    [ -x "$FF" ] || FF="$(command -v firefox || true)"
  fi
  [ -n "$FF" ] || { echo "phone-shot.sh: no firefox for the fallback"; return 1; }
  out="$base.png"
  # Its own profile and no hand-over to a Firefox that is open: two fallbacks at once on the default profile left one
  # waiting for ever (a CI run, 900 s). It is also ended after PHONE_FF_WAIT seconds (60).
  # A Windows Firefox gets its profile in the Windows temp folder: files it writes into a WSL folder can belong to
  # another user there, and then the scratch folder cannot be removed (seen in CI: `rm: ... Permission denied`).
  local prof="$tmp/ffprofile" wtemp="" limit=()
  if [ "${FF#/mnt/}" != "$FF" ]; then
    local cmd; cmd="$(command -v cmd.exe || echo /mnt/c/Windows/System32/cmd.exe)"
    wtemp="$(cd /mnt/c 2>/dev/null && "$cmd" /c 'echo %TEMP%' 2>/dev/null | tr -d '\r')" || wtemp=""
    [ -z "$wtemp" ] || wtemp="$(wslpath "$wtemp" 2>/dev/null)" || wtemp=""
    if [ -n "$wtemp" ] && [ -d "$wtemp" ] && ffwin="$(mktemp -d "$wtemp/phone-ff-XXXXXX" 2>/dev/null)"; then
      trap 'rm -rf "$tmp" "$ffwin" 2>/dev/null || true' EXIT
      prof="$(wslpath -w "$ffwin")"
    else
      mkdir -p "$prof"; prof="$(wslpath -w "$prof")"
    fi
  else
    mkdir -p "$prof"
  fi
  ! command -v timeout >/dev/null 2>&1 || limit=(timeout "${PHONE_FF_WAIT:-60}")
  if [ "${url#file://}" != "$url" ] && [ "${FF#/mnt/c}" != "$FF" ]; then url="file:///$(wslpath -w "${url#file://}" | sed 's#\\#/#g')"; fi
  "${limit[@]}" "$FF" --headless --no-remote --profile "$prof" --screenshot "$( [ "${FF#/mnt/c}" != "$FF" ] && wslpath -w "$out" || echo "$out" )" --window-size=390,"${PHONE_FF_HEIGHT:-844}" "$url" >/dev/null 2>&1 || true
  [ -s "$out" ] || { echo "phone-shot.sh: firefox fallback produced no file"; return 1; }
  set -- $(od -An -v -tu1 -j16 -N8 "$out")   # a PNG's width and height: four bytes each, from byte 16
  echo "png $out $(( $1 << 24 | $2 << 16 | $3 << 8 | $4 ))x$(( $5 << 24 | $6 << 16 | $7 << 8 | $8 ))"
}
# page <kind> <source> [arg]: sets url to the page of one item
page() {
  local kind="$1" src="$2" arg4="${3:-}"
  case "$kind" in
  url)  url="$src" ;;
  html) url="file://$(readlink -f "$src")" ;;
  md)
    python3 "$here/md2html.py" "$src" > "$tmp/body.html"
    # the page is written to a scratch folder: a picture the file links by relative path is looked up beside the file
    basehref="$(python3 -c 'import html, os, pathlib, sys; print("<base href=\"%s/\">" % html.escape(pathlib.Path(os.path.realpath(sys.argv[1])).parent.as_uri()))' "$src")"
    wrap "${src##*/}" "$tmp/body.html"; url="file://$tmp/page.html" ;;
  screens)
    python3 "$here/md2screens.py" "$src" > "$tmp/page.html" || { IFS= read -r why < "$tmp/page.html" || true; echo "$why"; exit 1; }
    url="file://$tmp/page.html" ;;
  text)
    range="${arg4:-}"
    { printf '<pre>'
      if [ -n "$range" ]; then sed -n "${range%-*},${range#*-}p" "$src" | nl -ba -v "${range%-*}" -w4 -s'  ' | esc
      else nl -ba -w4 -s'  ' "$src" | esc; fi
      printf '</pre>'; } > "$tmp/body.html"
    wrap "${src##*/}${range:+ lines $range}" "$tmp/body.html"; url="file://$tmp/page.html" ;;
  tmux)
    tmux has-session -t "$src" 2>/dev/null || { echo "phone-shot.sh: no tmux session '$src'"; exit 1; }
    if [ "$arg4" = "--no-ansi" ]; then tmux capture-pane -p -t "$src" > "$tmp/pane.txt"; else tmux capture-pane -e -p -t "$src" > "$tmp/pane.txt"; fi
    python3 - "$tmp/pane.txt" > "$tmp/body.html" <<'PY'
import html, re, sys
# minimal ANSI SGR -> HTML (colours 30-37/90-97, 38;5;n, bold, reset); anything else is dropped
C = ["#000","#c33","#3a3","#aa3","#36c","#a3a","#3aa","#ccc","#777","#f55","#5f5","#ff5","#59f","#f5f","#5ff","#fff"]
def c256(n):
    if n < 16: return C[n]
    if n >= 232: v = 8 + (n - 232) * 10; return "#%02x%02x%02x" % (v, v, v)
    n -= 16; r, g, b = n // 36, (n // 6) % 6, n % 6
    return "#%02x%02x%02x" % tuple(0 if x == 0 else 55 + x * 40 for x in (r, g, b))
out, fg, bg, bold, open_ = [], None, None, False, False
def style():
    s = []
    if fg: s.append("color:" + fg)
    if bg: s.append("background:" + bg)
    if bold: s.append("font-weight:bold")
    return ";".join(s)
text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
for tok in re.split(r"(\x1b\[[0-9;]*m)", text):
    if tok.startswith("\x1b["):
        ps = [int(p or 0) for p in tok[2:-1].split(";")] or [0]
        i = 0
        while i < len(ps):
            p = ps[i]
            if p == 0: fg = bg = None; bold = False
            elif p == 1: bold = True
            elif p == 22: bold = False
            elif p == 39: fg = None
            elif p == 49: bg = None
            elif 30 <= p <= 37: fg = C[p - 30]
            elif 90 <= p <= 97: fg = C[p - 90 + 8]
            elif 40 <= p <= 47: bg = C[p - 40]
            elif 100 <= p <= 107: bg = C[p - 100 + 8]
            elif p in (38, 48) and i + 2 < len(ps) and ps[i + 1] == 5:
                col = c256(ps[i + 2]); i += 2
                if p == 38: fg = col
                else: bg = col
            elif p in (38, 48) and i + 4 < len(ps) and ps[i + 1] == 2:
                col = "#%02x%02x%02x" % tuple(ps[i + 2:i + 5]); i += 4
                if p == 38: fg = col
                else: bg = col
            i += 1
        if open_: out.append("</span>"); open_ = False
        st = style()
        if st: out.append('<span style="%s">' % st); open_ = True
    else:
        out.append(html.escape(tok))
if open_: out.append("</span>")
sys.stdout.write('<pre class="term">' + "".join(out).rstrip("\n") + "</pre>")
PY
    wrap "tmux $src" "$tmp/body.html"; url="file://$tmp/page.html" ;;
  *) echo "phone-shot.sh: unknown kind '$kind' (url|html|md|screens|card|set|text|tmux)"; exit 2 ;;
  esac
}
if [ "$kind" = card ]; then
  label="$3"; title="${4:-}"; answer="${5:-}"; ckind="${6:-}"; csrc="${7:-}"; of="${8:-}"
  case "$ckind" in [0-9]*/[0-9]*) of="$ckind"; ckind="" ;; esac
  [ -n "$title" ] && [ -n "$answer" ] || { echo "phone-shot.sh: card needs <label> <title> <answer> [png|html|md|tmux <source>] [K/N]"; exit 2; }
  cuts=""; pics=()
  case "$ckind" in
    "") ;;
    png) [ -f "$csrc" ] || { echo "not a card: no picture file $csrc"; exit 1; }; pics=("$csrc") ;;
    html|md|tmux)
      [ -n "$csrc" ] || { echo "phone-shot.sh: card $ckind needs a source"; exit 2; }
      if [ "$ckind" = html ]; then
        case "$csrc" in http://*|https://*|file://*) url="$csrc" ;; *) [ -f "$csrc" ] || { echo "not a card: no file $csrc"; exit 1; }; page html "$csrc" ;; esac
      else
        [ "$ckind" = tmux ] || [ -f "$csrc" ] || { echo "not a card: no file $csrc"; exit 1; }
        page "$ckind" "$csrc"
      fi
      # the content alone first, as tall as it is; its parts, stacked, are cut again to the room a card has
      shoot "$tmp/content" "$url" > "$tmp/content.out" || { cat "$tmp/content.out"; exit 1; }
      while read -r w f _; do [ "$w" = png ] && pics+=("$f"); done < "$tmp/content.out"
      [ "${#pics[@]}" -gt 0 ] || { echo "phone-shot.sh: no picture: the content of the card was not drawn"; exit 1; }
      cuts="$tmp/content.cuts.json"; [ -f "$cuts" ] || cuts="" ;;
    *) echo "phone-shot.sh: unknown card content '$ckind' (png|html|md|tmux)"; exit 2 ;;
  esac
  python3 "$here/md2screens.py" --card "$label" "$title" "$answer" "$of" "$cuts" ${pics[@]+"${pics[@]}"} > "$tmp/card.html" || { IFS= read -r why < "$tmp/card.html" || true; echo "$why"; exit 1; }
  url="file://$tmp/card.html"
else
  page "$kind" "$src" "$arg4"
fi
shoot "$base" "$url"
