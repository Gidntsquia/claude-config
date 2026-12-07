#!/usr/bin/env bats
# The page phone-shot.sh builds from a Markdown file, read through a picture taker that keeps the page it is handed.

load ../helpers/common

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
  assert_output --partial "<base href=\"file://$(cd "$W/run" && pwd -P)/\">"
  assert_output --partial '<img alt="screen 1" src="report/01.png">'
}
