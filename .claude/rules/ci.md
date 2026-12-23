---
paths:
  - ".github/**"
  - "test/runner/**"
---

# What the CI runners did, by run number.

- Windows Git Bash (the CI runner): `.gitattributes` keeps text files LF; Python there defaults to cp1252, prints CRLF and ignores `TZ=America/New_York` (use `EST5EDT`), so tools open files with `encoding="utf-8"` and reconfigure stdout; `-I` ignores `PYTHONUTF8`. git and python3 are outside `/usr/bin`. There is no Windows machine here: push and read the `test (windows-latest)` log.
- CI's macOS jobs run on `macos-15` (arm64), not `macos-latest`: that label is the `macos-26-arm64` image, whose pool left a job queued until GitHub cancelled it after 15 min with no step run ("The job was not acquired by Runner of type hosted even after multiple attempts"; runs 49929038489, 49971842362, 50095495059). Pushed 4 min apart on 2026-12-17, the `macos-15` job started in 3 s while the `macos-latest` one stayed queued (runs 50096025192, 50095495059). `macos-15-intel` failed in its place: 28 min to `brew install tmux`, machine tier 18 of 20 min, `mcp-servers.bats` helper start over its 180 s (cold uv), the real Maven run exit 1 (run 49980482598). With tmux built from its release tarball and uv warmed first, the Intel machine tier still ran past its 20 min at 3 and at 4 files at once (probe run 50122493485), so Intel is out. Three `install` runs started within 2 min of each other left one `macos-15` job without a runner too (run 50112757277; the other two started after 3 s and 10 min), and of probe jobs queued three at a time on the arm64 labels most never started: start a run of the same commit after the one before it has its macOS runner. That did not prevent run 50162671696 (one run alone, `macos-15`, no runner): the `rerun-mac` workflow reruns such a job, and by hand it is `gh run rerun <id> --failed`. The assistant server prints its projects root with forward slashes on Windows (`slashed()`), as `install.sh` writes it.
- A `wsl` job stuck in `setup-wsl` (about 1 min otherwise) is a runner that hangs: a `timeout-minutes` on the step did not end it in 29 min (run 50365342174, 2026-12-18). Cancel the run; nothing of this repo had run.
