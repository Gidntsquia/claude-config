# CI red, Dec 2026: three gaps settled (fastbats on bash 3.2, Windows paths in claude-config.json, the run limit)

Answers: why fastbats prints the wrong line under bash 3.2 and the tested fix, what form install.sh writes `projects` in on Windows and who reads it, what TEST_MAX_RUN_S is meant to limit, measured CI quick-step times.

Researched 2026-12-16, 6:51–6:57 PM ET.

## fastbats line number under bash 3.2 (reproduced)

- `docker run --rm --init -v <copy>:/w:ro -w /w bash:3.2 bash lib/fastbats test-engine/cases.bats`: the `false` at `test/fixtures/test-engine/cases.bats:17` is reported as line 15 under bash 3.2.57 and line 17 under bash 5.3.9. The other line reports match (27, 28, 11, 37).
- Cause: inside an ERR trap bash 3.2 resets `LINENO` and the caller's `BASH_LINENO` entry to the line where the function starts. Responsible: `test/lib/fastbats:101`, `line="${BASH_LINENO[$((i - 1))]}"` in `__fb_err`, when the failing frame is the test function itself (i=1). Traps: lines 128 (`run`), 181 (setup_file), 216 (per test). Passing `"$LINENO"` in the trap string still gave 15.

### The fix that printed 17 under both

1. After `trap '__fb_exit' EXIT` (line 215) add:
   `if [ "${BASH_VERSINFO[0]}" -lt 4 ]; then set -T; trap '[ "${BASH_SOURCE[0]}" != "$__fb_src" ] || { __fb_lp=${__fb_ln:-}; __fb_ln=$LINENO; }' DEBUG; fi`
2. All three ERR traps become `trap '__fb_err "$?" "$BASH_COMMAND" "${__fb_lp:-}"' ERR`.
3. At line 101, after the `BASH_LINENO` assignment: `[ "$i" -gt 1 ] || line="${3:-$line}";`

`__fb_lp` is the line before the last, because the DEBUG trap also fires for the ERR trap's own command. Under bash 3.2 the output differs from the original only in `line 15` → `line 17`; under bash 5.3 it is identical (no DEBUG trap there). Not timed on a long file under 3.2.

Set aside: skipping the line check under bash 3.2, or running the fastbats cases only where fastbats is the engine; both leave fastbats wrong on a stock Mac, where plain `test/run` uses it.

## Windows paths in `~/.claude/claude-config.json`

- `install.sh:169` (`projects`, default `$HOME/files`) and the raw `$R` (`repo`) are written at `install.sh:706-708` in MSYS form (`/c/Users/...`), with no `cygpath -m`. Only `settings_rules` (line 184) and the plugin-dir check (line 294) convert, and those go into settings.json.
- Readers of `projects`, none of which get MSYS path translation on Windows: `planner-mcp/catalog.py:97-101` (Windows Python), `assistant/mcp/server.py:44-53` (Windows Python), `agents/report-writer/cards.mjs:19-24` (Node).
- No Windows install test checks the form: `test/machine/install-windows.bats` (feature `windows-install`) has no mention of `claude-config.json`, `projects` or `cygpath`.
- Inferred from code and the CI log; no Windows machine here.

## `assistant/mcp/server.py` and Windows

- Paths from `~`: `RA_SCRIPTS` (line 33), `HOME` (39), `_files_root()` (43–55), `CLAUDE_JSON` (59–60), `LOG_TSV` (61), `TOOLS` (62), `PROJECTS` (70). Windows Python takes `~` from USERPROFILE, not HOME.
- No doc says the assistant runs on native Windows; `INSTALL.md:29` says "tmux and the terminal setup need WSL", and the assistant drives tmux panes (`server.py:8`).

## What `TEST_MAX_RUN_S` limits

- Documented as the change-run limit (10 s): `TESTING.md:51,70`, `docs/test-speed.md:5,18,40`, `CHANGELOG.md:47`.
- Commit 04743f2 (2026-12-06) deliberately applied 30 s to the full quick tier on macOS and Windows: `install.yml:75-76`, and `test/run:674-675` (`[ "$CHANGE" = 1 ] || [ -n "${TEST_MAX_RUN_S:-}" ]`). No measured time supported 30 s.
- No test pins the run limit: nothing in `test/quick/test-run*.bats`, `test/machine/test-run*.bats` or `test/helpers/test-run.bash` names `TEST_MAX_RUN_S` or `run took`.
- With the variable empty (Linux CI), the limit is 10 s and applies to change runs only.

### Measured `test/run quick` step times

- Windows, current 265-test suite: 135 s (run 49929038489), 193 s (49903917873). Six earlier PR runs on the older suite: 396–647 s. `--only windows-install`: 58 and 80 s.
- macOS, current suite: 50 s (one run). Older suite: 125–392 s. Machine step: 1213 s in 49903917873 (the 20 min cap), 62–130 s in the PR runs, when files ran one per core (corrected 2026-12-17: 11.2 min median at `TEST_JOBS` 3, `test-wait-ci-runs.md`).

### Ranked

1. Make `test/run` apply the run limit to change runs only (drop the `|| [ -n "${TEST_MAX_RUN_S:-}" ]` clause at `test/run:675`) and drop `TEST_MAX_RUN_S` from the CI quick step: it matches what the docs say the limit is for, and the per-test and per-file limits already catch slow quick files in CI.
2. Size a full-tier limit from measured times: three runs are too few, and the older runs varied 396–647 s.
