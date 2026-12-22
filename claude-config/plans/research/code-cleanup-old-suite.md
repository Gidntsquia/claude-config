# The 774-test suite of before the cut, run over today's code: what passes, how to run it for one part, which programs it proves
Answers: can the old tests of commit 4e8cb43 prove a cleanup changed nothing, which fail already, how long each part takes, which programs need recorded outputs besides.

Found 2026-12-19, 12:43-1:15 PM ET, at commit 2582952, by a researcher; the set-up below was tried again at 1:23 PM ET (four files, all passed).

## What runs

- The 99 bats files of files.txt, one at a time, plus pytest take about 13 min. 675 tests: 635 pass, 38 skip themselves, 2 fail. All 21 pytest tests pass.
- By part: autopilot 248 s, run-agent about 4 min, install about 1 min, phone-cuts 36 s, phone-screens 25 s, judge-loop 22 s, evaluator-macos 20 s, report-writer 12 s, wsl-tools 10 s, restore-sessions 7 s.
- The 2 that fail already, so no sign of a broken cleanup: test 2 of machine/run-agent-step.bats ("two hours before the window"), and machine/usage-guard-cases.bats (its inner suite: 285 passed, 5 failed, the same on 4e8cb43, because the sandbox has an empty HOME).
- Left out of files.txt: {quick,machine}/records.bats and {quick,machine}/release-tools.bats (all 31 tests fail, they copy deleted bin/release programs), and 68 tests that need a container, a real Windows session or the old runner (docker/install, wsl/real, machine/real-usage, machine/install-stock, machine/install-windows, the runner's own, 2 of machine/standins).
- The 38 skips prove nothing (macOS only, live windows, tools missing in the sandbox).

## How to run it

box, suite, all, files.txt and bin/claude stand in plans/research/old-suite/. box is a bwrap sandbox: disk read-only but for its own folder, private /tmp, no /mnt, own process table, empty HOME, stand-in claude. Never run the old files without it: install.sh's scenarios would find the real claude.

    T=<new scratch folder>; R=~/files/claude-config
    cp -a "$R/plans/research/old-suite/." "$T/"; cd "$T"; mkdir -p tmp acct logs uv-cache
    for p in bats jq node npm npx uv uvx; do ln -s "$(command -v $p)" "bin/$p"; done
    git clone -q --no-hardlinks "$R" clone; cd clone; git checkout -q <commit>
    rm -rf test skills/weekly-roundup/tests
    git -C "$R" archive 4e8cb43 test skills/weekly-roundup/tests | tar x
    cd "$T"; ./suite <label> quick/statusline.bats machine/install-fresh.bats   # or ./all <label>
    ./box uv run --quiet --no-project --with pytest python -m pytest -q -p no:cacheprovider skills/weekly-roundup/tests

Compare the ok / not ok names in logs/<label>/ with a run over the starting commit, not the exit codes.

## Which programs it proves

Measured by negating one `if` at a time, 5-10 per program, or by reading where the row says so.

| Program | Old tests alone | Needed besides |
|---|---|---|
| assistant/mcp/server.py | no, 0 of 8 caught | recorded outputs, the assistant project's own tests |
| assistant/hooks/guard.py | yes, 8 of 8 | - |
| autopilot.py | probably (about 60 tests, by reading) | REPORT.md and prompts compared |
| judge-loop.py | mostly, 4 of 6 (missed lines 360, 530) | page.html, state.json, results.tsv |
| report-writer check.py | no, 5 of 10 | every PASS/FAIL line over good and broken reports |
| report-writer build.py | mostly, 7 of 8 | bytes of the built page |
| gather_data.py | no, 5 of 8 (missed 377, 606, 895); embed_pool.py none | the full JSON output |
| run-agent | yes, about 190 tests; parse.py 5 of 6 | a table of time spellings |
| install.sh | yes for links, settings, --check, updates; not --terminal or Windows | CI |
| statusline.sh | no, 11 tests match parts | raw bytes over a set of inputs |
| restore-sessions, test-speedup | yes | - |
| local-tools/common | mostly | HTML bytes of md2html, md2screens |
| local-tools/wsl scripts | yes; winctl.ps1 and screen-capture.ps1 not at all (emptied, nothing failed) | hand checks on this machine |
| local-tools/macos | logic with stand-ins | the macOS CI job |
| planner-mcp/catalog.py | no, 3 of 8 | catalog output over a fixed folder |
| helper-mcp/server.py | yes, 5 of 5 | output of check-wiki-quotes and stamp-wiki |
