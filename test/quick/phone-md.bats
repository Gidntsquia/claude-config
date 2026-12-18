#!/usr/bin/env bats
# The page phone-shot.sh builds from a Markdown file, read through a picture taker that keeps the page it is handed.

load ../helpers/common
load ../helpers/pyhost

# one Python for the file: every python3 the tests start is a fork of it (test/helpers/pyhost.bash)
setup_file() { pyhost_start; }
teardown_file() { pyhost_stop; }

setup() {
  W="$(mktemp -d)"
  mkdir -p "$W/cap" "$W/bin" "$W/run/report" "$W/ph"
  cp "$BATS_TEST_DIRNAME/../../local-tools/common/phone-shot.sh" "$BATS_TEST_DIRNAME/../../local-tools/common/md2html.py" "$W/cap/"
  # macOS hands the page to phone-bidi.py, elsewhere to node: both stand-ins copy it to <out>.html
  printf 'import shutil, sys\nshutil.copy(sys.argv[2][len("file://"):], sys.argv[1] + ".html")\n' > "$W/cap/phone-bidi.py"
  printf '#!/bin/bash\ncp "${3#file://}" "$2.html"\n' > "$W/bin/node"
  chmod +x "$W/bin/node"
}

teardown() { rm -rf "$W"; }

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "a Markdown file's pictures linked by relative path are looked up beside the file, not beside the page built from it" {
  printf '# Run\n\n## 1 of 1: Start it\n\n![screen 1](report/01.png)\n' > "$W/run/REPORT.md"
  cd "$W"
  PATH="$W/bin:$PATH" run "$W/cap/phone-shot.sh" "$W/ph/01" md run/REPORT.md
  assert_success
  run cat "$W/ph/01.html"
  # the picture's address, worked out from the page's <base href> as a browser does, is a file that exists
  : > "$W/run/report/01.png"
  python3 -c '
import os, re, sys, urllib.parse, urllib.request
page = open(sys.argv[1], encoding="utf-8").read()
base = re.search(r"<base href=\"([^\"]*)\">", page).group(1)
src = re.search(r"<img [^>]*src=\"([^\"]*)\"", page).group(1)
url = urllib.parse.urlsplit(urllib.parse.urljoin(base, src))
path = urllib.request.url2pathname(url.path)
sys.exit(0 if url.scheme == "file" and os.path.isfile(path) else "the picture resolves to %s, which is no file" % path)' "$W/ph/01.html"
  assert_output --partial '<img alt="screen 1" src="report/01.png">'
}

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "a comment in a Markdown file is not shown, and a picture under a part comment is a full-width block that starts a part" {
  printf '<!-- Run: text of each screen -->\n\n<!-- part -->\n<!-- 1 of 2: Start it\n- Start: sh go.sh\n-->\n![1 of 2: Start it](report/01.png)\n\n<!-- part -->\n![2 of 2: The run](report/02.png)\n\nA line with <!-- hidden --> words.\n' > "$W/run/REPORT.md"
  cd "$W"
  PATH="$W/bin:$PATH" run "$W/cap/phone-shot.sh" "$W/ph/02" md run/REPORT.md
  assert_success
  run cat "$W/ph/02.html"
  refute_output --partial "Start: sh go.sh"
  refute_output --partial "hidden"
  refute_output --partial "&lt;!--"
  assert_output --partial '<p class="pic" data-part><img alt="1 of 2: Start it" src="report/01.png"></p>'
  assert_output --partial '<p class="pic" data-part><img alt="2 of 2: The run" src="report/02.png"></p>'
  assert_output --partial "<p>A line with words.</p>"
}
