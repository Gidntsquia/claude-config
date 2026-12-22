# CI red, Dec 2026: the macOS and Windows jobs

Answers: which tests fail on the Windows and macOS GitHub CI jobs and why, the 30 s run limit, the macOS machine-tier timeout, the runner that never started, how to fix each.

Researched 2026-12-16, 6:53 PM ET, from runs 49929038489 (commit 75f2879) and 49903917873 (commit 7d1a692). No Mac or Windows machine was used; the logs are the evidence. Logs come from `gh api repos/:owner/:repo/actions/jobs/<id>/logs`.

## Windows, run 49929038489 (job 153887395725, 3m57s)

Failed step: `test/run quick` (2m15s). Setup passed; `test/run --only windows-install` ended `PASS 7 tests`. Lines, word for word:

    FAILED agent-prompts: a pick for a kind of thing returns the earlier research that holds its practices
    FAILED assistant: assistant server: the projects root is $ASSISTANT_FILES, else projects in claude-config.json, else files in the home folder
    FAILED phone-pictures: a Markdown file's pictures linked by relative path are looked up beside the file, not beside the page built from it
    FAILED time: run took 135 s (limit 30 s)
    FAIL 4 of 265

### W1 agent-prompts (`test/quick/agent-prompts.bats:242`)

- Output: "No pick was made: `projects` in C:\Users\runneradmin\...\home\.claude\claude-config.json names no folder (it holds '/tmp/bats-run-KtYXQc/test/13/files')."
- The test writes the MSYS path `$BATS_TEST_TMPDIR/files` into `claude-config.json` (line 227); Windows Python cannot resolve it, so `planner-mcp/catalog.py:100` (`Path(root).is_dir()`) fails. Fails every time on Windows.
- Inferred, not run: `install.sh:169` and `install.sh:706` write `$PROJECTS` without `cygpath -m` on Windows, while `install.sh:184` converts the clone path. If so, a real Windows install has the same defect.

### W2 assistant (`test/quick/assistant.bats:94`)

- Output: `assistant/mcp/server.py, line 35: import launch as ra_launch` raises `ModuleNotFoundError: No module named 'launch'`.
- Cause: `server.py:33`, `RA_SCRIPTS = os.path.expanduser("~/.claude/skills/run-agent/scripts")`. Windows Python resolves `~` from USERPROFILE, not the test's HOME. With the import fixed, `HOME = os.path.expanduser("~")` (line 39) would still not equal the POSIX `$TEST_HOME/files`.
- Failing since commit 2e45f12 (first pushed 12-09). run-agent needs tmux and is already skipped on Windows.

### W3 phone-pictures (`test/quick/phone-md.bats:25`)

- The test expects `<base href="file:///c/Users/...">` built from a POSIX `pwd -P`; the tool wrote `<base href="file:///C:/Users/runneradmin/AppData/Local/Temp/tmp.E2FPlLZvOS/run/">`, the correct file URL for a Windows browser (`local-tools/common/phone-shot.sh:37`, `pathlib ... as_uri()`). The defect is in the test.

### W4 the run limit

- `.github/workflows/install.yml` sets `TEST_MAX_RUN_S: 30` on macOS and Windows for the quick step; `test/run:675` applies the run limit to a full quick run whenever it is set (logic from 04743f2, 2026-12-06).
- Windows quick takes 135–193 s with `TEST_JOBS` 6; macOS took 50 s. 30 s cannot pass on either.

## Windows, run 49903917873 (job 153798324200, 5m09s)

`FAIL 7 of 265`: the same W1–W3, `FAILED time: run took 193 s (limit 30 s)`, and three timing failures that did not come back:

- `FAILED test-runner: bin/release/faults: fewer than three faults, a patch that edits tests and one that does not apply all fail took 15.3 s (limit 15 s)`
- `FAILED test-runner: bin/release/faults and repeat without --release print release-only and exit 2, starting nothing took 17.6 s (limit 15 s)`
- `FAILED test-runner: test/run: a list whose features all have tests passes and says how many it counted` (its inner run printed `FAILED time: run took 13 s (limit 10 s)`, `test/quick/test-run-features.bats:15`)

## macOS, run 49929038489 (job 153887395360)

Cancelled after 15m01s with no step run: "The job was not acquired by Runner of type hosted even after multiple attempts", with a notice about macOS arm64 capacity. A GitHub runner capacity problem; no log exists.

## macOS, run 49903917873 (job 153798324313, 22m01s, after a 10 min queue)

`test/run quick` (50 s):

    FAILED phone-pictures: a screen too tall for a phone goes on in a screen of the same title that opens with the same Answer
    FAILED test-runner: fastbats gives every case its verdict: failures, skips, teardown, setup_file, run
    FAILED time: run took 50 s (limit 30 s)
    FAIL 3 of 265

`test/run machine`: "The action 'test/run machine' has timed out after 20 minutes", still passing tests.

### M1 phone-screens (`test/quick/phone-screens.bats:91-93`)

- Expected `2 of        4`, got `2 of 4`: line 91 sets `n=$(... | wc -l)`, and BSD `wc -l` pads its number. The defect is in the test.

### M2 fastbats line number (`test/quick/test-engine.bats:17`)

- `assert_line "# (in test file $f, line 17)"`; fastbats printed `line 15` (the `@test` line) for the `false` at `test/fixtures/test-engine/cases.bats:17`.
- fastbats reads the line from `BASH_LINENO` (`test/lib/fastbats:101`); the macOS image has bash 3.2.57. Passes on Windows (bash 5.3) and Ubuntu. That bash 3.2 is the cause is inferred.
- fastbats came in 17e8c9d (2026-12-16) and is not the engine CI uses.

### M3 machine-tier timeout

- 17e8c9d changed `test/run:337` from `JOBS="${TEST_JOBS:-$(cores)}"` to `JOBS="${TEST_JOBS:-1}"`. The workflow's `test/run machine` step sets no `TEST_JOBS` and has `timeout-minutes: 20`, so the machine files run one at a time: 43 files finished in 20 min (autopilot 137 s, autopilot-report 130 s, autopilot-run 94 s, iterm2 76 s).

### Whether macOS still fails at 75f2879

Not seen (no runner). Between 7d1a692 and 75f2879 only 5 weekly-roundup files changed, so the same failures are expected.

## Runner images

- macOS: macos-26-arm64 20261215.0569.1, macOS 26.7.3, bash 3.2.57, python3 3.15.3, Firefox 162.0, tmux 3.8a, bats 1.14.0.
- Windows: windows-2025-vs2026 20261207.335.1, Git Bash bash 5.3.20, Python 3.12.10, Node 22.23.5, Firefox 161.0.1, bats 1.13.0 (npm).

## Fixes, ranked

1. Workflow first, because these two settings fail every macOS and Windows run whatever the tests do: drop `TEST_MAX_RUN_S` from the `test/run quick` env (or set it to about 300), and give the `test/run machine` step `TEST_JOBS: '3'` (the old one-file-per-core default on the 3-core runner; AGENTS.md says 6 slots made run-agent waits time out) and/or a longer `timeout-minutes`.
2. `phone-md.bats:25`: build the expected path with `pwd -W` on Windows.
3. `phone-screens.bats:91`: strip the `wc -l` padding (`$(( $(... | wc -l) ))`).
4. `test-engine.bats:17` on macOS: fix fastbats' line lookup for bash 3.2, or skip the line check under bash 3.2 with a reason.
5. `assistant.bats:94`: skip on Windows with the run-agent reason ("needs tmux, which Windows Git Bash lacks"), or make `server.py` find the scripts and home from HOME.
6. `agent-prompts.bats:242`: write `cygpath -m "$root"` on Windows in the test; separately `install.sh` writes `projects` through `cygpath -m` as line 184 does.

## Practices that apply

- `plans/research/test-speed.md:7-10,62,70`: same script locally and in CI; a limit fits the measured times.
- AGENTS.md: Windows Python ignores HOME and prints C: paths; macOS has bash 3.2 and BSD tools; a test that cannot run on a system skips with a reason, and a file skipped whole on Windows carries `# not on Windows: <why>`; `TEST_JOBS` is picked by the runner.
- `plans/research/mac-handoff.md:41,49`: with no Mac or Windows here, a fix is proven only by pushing and reading the next run.

## Not settled

- Whether bash 3.2's `BASH_LINENO` is the exact cause of M2.
- Whether a real Windows install writes a POSIX `projects` path (W1).
