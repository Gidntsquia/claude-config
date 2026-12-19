#!/usr/bin/env bash
# Stand-in phone-shot.sh for the autopilot tests: writes a PNG header of one phone screen and the `png` line.
# With a file "$FAKE_CTL/cuts" it also writes that file as <base>.cuts.json, as the real tool writes its measured numbers.
# The real tool is tested in test/tools.bats.
base="$1"; src="$3"
[ -f "$src" ] || { echo "phone-shot.sh: no picture: $src is missing"; exit 1; }
printf '\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR\x00\x00\x03\x0c\x00\x00\x06\x98\x08\x02\x00\x00\x00' > "$base.png"   # 780 by 1688
if [ -f "${FAKE_CTL:-}/cuts" ]; then cp "$FAKE_CTL/cuts" "$base.cuts.json"; fi
echo "png $base.png 780x1688"
