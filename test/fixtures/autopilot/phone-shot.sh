#!/usr/bin/env bash
# Stand-in phone-shot.sh for the autopilot tests: writes a PNG header of one phone screen and the `png` line.
# With a file "$FAKE_CTL/cuts" it also writes that file as <base>.cuts.json, as the real tool writes its measured numbers.
# The real tool is compared in test/machine/autopilot.bats.
base="$1"; src="$3"
[ -f "$src" ] || { echo "phone-shot.sh: no picture: $src is missing"; exit 1; }
python3 -c 'import struct, sys
open(sys.argv[1], "wb").write(b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 780, 1688) + b"\x08\x02\x00\x00\x00")' "$base.png"
if [ -f "${FAKE_CTL:-}/cuts" ]; then cp "$FAKE_CTL/cuts" "$base.cuts.json"; fi
echo "png $base.png 780x1688"
