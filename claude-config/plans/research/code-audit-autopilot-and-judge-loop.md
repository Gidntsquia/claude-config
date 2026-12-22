# Code audit: autopilot.py (2,726 lines) and judge-loop.py (1,327 lines)
Answers: where autopilot.py and judge-loop.py have bugs, duplicates, giant functions, hidden errors and waste; how to split each into a package beside an unchanged entry file; which printed lines, run files and names the agents, skills and tests read.

Found 2026-12-19, 12:34 ET, at commit 2582952, by a researcher. ap = `skills/autopilot/scripts/autopilot.py`, jl = `skills/judge-loop/scripts/judge-loop.py`. "Reproduced" = by a small stand-in program; the rest is from reading. Fault letters as in code-audit-shell-scripts.md.

## Bugs (J)

1. Reproduced in part: jl986-996, `cmd_cand`: a commit refused by a pre-commit hook followed by `checkout -f` deletes the worker's edits and new files. Fix: return to the home branch only after the commit succeeded; on a failed commit raise `Stop` and leave the work.
2. Reproduced: ap442 `kill_group` takes 6.0 s on a child that died at once, because the unreaped child still counts as alive, so each server stop (ap535, ap1191) and each timed-out command (ap483) costs 6 s. Fix: take the Popen and call `poll()` in the loop, keeping the pid form for `kill_job` (ap692).
3. ap526, 529, 2220 glob `<label>.<id>*.png`, so `c1` also matches `c10`.
4. jl786, 788 print `abs(score)`, so -9.5 shows as 9.5.
5. jl539-559 never add the cost of a first attempt that died.
6. ap466 treats a server answering 404 as not up and waits 30 s.
7. jl240 leaves a timed-out command's children running.

## The other faults

- **A**, about 15 places: module docstrings ap2-29, jl2-32 (cut to purpose, usage, exit codes), autopilot.sh:16, ap30-31, 183-184, 378-379, 459, 858, 1323, 2374, 2627, jl43, 46. jl61 says a test compares the text with the template; none does. Reasons missing at `noqa: BLE001` ap65, 468, 759, 1362. Six `noqa: E731` lambdas become `def`s (ap926, 1205, 1738, 2118, 2467, 2564).
- **B** 11 functions over 40 lines in ap, 7 in jl. Split first: `screens` ap2441 165 (one function per screen), `survey` ap1396 75 (builders, checkers, judge, next step), `job_checker` ap943 70, `criteria` ap182 57, `cmd_page` jl1209 81, `cmd_round` jl1007 75, `converse` jl465 72, `read_section` jl94 69. Nesting reaches 5 at ap512, 1188.
- **C** ap: 148 lines over 120 characters, longest 212. Nested conditional expressions ap951, 1012, 1411, 1415, 1426, 1446, 1462, 1693, jl822. One-letter assignments: 304 in ap, 188 in jl. Unrelated constants in one tuple ap56, 57, 2013. Densest: ap505-511, 1697, 1842, 2286, 2392, 2494, 2574-2579.
- **D** Screen capture ap519-532 and 1180-1188 (one `capture`); token sum ap1205, 1283; ledger cache rule ap1246, 1295; criteria.json parsed at ap186, 370, 1390, 1520 (one `read_json`); kept commit from the `done` file ap944, 1063, 1815, 1859 (one `done_commit`); results JSON ap1389, 1816, 1883, 2254, 2466; "uncommitted changes" refusal ap1511, 1612, 1916; gallery clean-up ap1172, 2215; hand-made plurals ap893, 951, 1537, 1559, 1626, 1697, 1807 (use `plural`, ap2141); jl file_blocks 391 / show_files 1159; target-met block jl945-948 / 1067-1070; unreadable loop jl264-267 / 799-804; empty record jl541, 637, 677.
- **E** `except Exception` ap65, 118, 468, 759, 1362, jl184, 549, 1319. `read` (ap79) turns every OSError into "", so a missing state.json becomes {} and fails later with a KeyError. ap1362 keeps the message without the traceback. ap1346 and 2448 drop the error `criteria()` returns. `start_server` goes on silently after 30 s.
- **F** `sh` of `crit_list` (ap833), `loop` of `show_files` (jl1159), loop variables ap898, jl144, `abspath(realpath())` jl57, the PERSON_TEXT fallback jl59-70, 600, Windows fallbacks ap119, 62-66 (the program needs `os.killpg`). `AUTOPILOT_PROJECTS`, `AUTOPILOT_CHECK_TIMEOUT` are named nowhere else. test/fixtures/autopilot/plain-report.py is called by no test. Support for runs made by older versions (ap858-859, 1069-1075, 1323-1325, 1693, 2217-2233, 2374-2375, 2627-2628): only if no project holds such a run, because `init --from` and `report --against` read old runs.
- **G** One `git show` per code file per builder (ap2322; one `git grep -c ""` does it, still counting empty files as 0); `ps` twice per running job per status (ap1248, 646); `fit` lays all pages out again for each dropped line (ap2078); state and criteria.json read again within one call (ap1401-1403); reference files read and encoded again for each judge (jl670-672).
- **H** Arguments parsed by hand jl1299-1315; help cut from autopilot.sh's comment at ap2718.
- **I** `say` exits the program and commands rely on that as a hidden return (ap1529, 1601, 1855, 1866). Target: a command returns its line, a refusal raises, `main` prints and exits. Job letters b, k, j, m, g, d clash. autopilot's SKILL.md says at most 10 screens with no written sentence; the code has `SCREENS_MAX` 16 and sentences.

Helpers of the same name in the two programs (`load`, `save`, `git`, time, one-line text, run a command) behave differently: no shared library between the two skills, because each is installed as its own folder.

## The split

Both entry paths stay; the code goes into a package beside each. Imports go one way.

**autopilot**: `autopilot.py` keeps `main()` and `START` (about 60 lines). Package `scripts/autopilot_lib/` (not `autopilot`, which would clash), reached by the .sh and by detached jobs because both set `sys.path[0]` to `scripts/`.

| Module | Holds |
|---|---|
| util | say, die, read, write, append, read_json (new), git, git_ok, et, clip, mins, span, natural, plural, sentence, cap, listing, money, count |
| state | project_root, find_run, load, save, round and phase helpers, worktree and branch names, dirty, jf, done_commit (new), out_of_round, directions_due, assumed |
| criteria | criteria, phase_no, n_phases, upto, gallery_items, crit_hash, frozen, crit_list, mark_passes |
| directions | directive_parts, idea, direction, STOP_WORDS, plan_words, directions_wrong |
| checks | phone_shot, png_size, capture (new), kill_group, start_server, run_command, run_checks, copy_protected, behaviour, checker_tests, run_tests, passed, failing, checkout, drop_checkout, results_md |
| findings | finding_of, titled, same, findings, open_findings, build_says, checker_lines, clean_builds, best_build, lead_of |
| jobs | alive, logs_of, stall_min, job_state, kill_job, spawn, note, Beat, reset_time, last_result, run_claude, at_cost_cap |
| costs | log_cost, ledger, interactive_tokens, all_costs, dollars_of, figures |
| survey | absorb, survey, status_line |
| sessions | job_builder, job_directions, job_checker, keep_only, job_judge, job_merge, write_gallery, GALLERY_PAGE, job_gallery, cmd_job |
| commands | every other cmd_*, allow_note, numbers, reset_branches |
| layout | PAGE, rows, bar_h, title_h, line_h, pages, clause_cut, fit, ans_h, output_fit, hide |
| report | namer, scrubber, report_gallery, run_lines, built_files, compiled, code_lines, by_folder, code_shape, judge_reason, direction_screen, screens, cmd_report; imported only for `report` |

Pass `START`, `HERE`, `SH` down from one place: phone_shot, reset_time and cmd_evaluator build `../..` paths from them.

**judge-loop**: `judge-loop.py` stays executable at its path with usage and `main` (about 60 lines). Package `scripts/judged_loop/`: `section` (read_section, refuse, seconds), `files` (now_et, load, save, num, hashes, items_of; `Stop` here if section or files raise it), `loop` (Loop), `messages` (prompt sections, blocks, parse_item, parse_claims, person texts), `judges` (converse, launch, judge, second_pass, confirmed, judge_sets), `anchors`, `commands` (cmd_* except page), `page` (cmd_page, imported only for `page`). `TEMPLATES` must still resolve to `skills/judge-loop/prompts`.

Start time: ap is already cached as an import (95 ms to compile, 1.6 ms cached) and stays about level; jl should gain about 30 ms a start (estimate). 12 small cached modules load 1.7 ms slower than one file.

Order: J1 and J2, then D, E, F, then the split, then B and C inside the new modules, because moving code before it is de-duplicated moves every fault twice.

## What must not change, and who reads it

- autopilot: the path `~/.claude/skills/autopilot/scripts/autopilot.sh` (agents/director.md's permission rule, orchestrator.md, evaluator.md:236-245, SKILL.md); one line per subcommand; exit 0, 1 refused, 2 no subcommand; line starts `refused: `, `already `, `not started`; `usage limit until <time>`; the status line's end `next: ` with worktrees, directions, launch <k>, check <k>, judge, round, phase, gallery, report, cleanup, evaluator, wait, optional `--restart`, `stopped: directions`, `capped` (orchestrator.md:20-75).
- Texts the tests grep (test/helpers/autopilot.bash, test/autopilot.bats): `next: check 1; check 2`, `kept: b1`, `b2 merged into main`, `every branch starts at b2's commit`, `b2 is the only clean build of the round; kept without a judge`, `b2 is kept as branch auto/<run>/kept`, the round-limit Answer, `1 of 2 checks failed: The answer file holds 42.`; the `# why: branch …autopilot.py:caps` line moves with `caps`.
- Run files under `plans/auto/<run>/` (state.json, criteria.json, jobs/, logs/, results/, findings/, checks/, judge/, directions/, checker-tests/, protected/, JUDGE.md, ASSUMED.md, NOTDONE.md, gallery/, report/screens.txt, REPORT.md with its comment format), plans/auto/baseline.json, branches `auto/<run>/b<k>` and `/kept`, worktrees under `$AUTOPILOT_HOME/wt/`.
- Lines the agents write: `finding:`, `note:`, `fixed:`, `left:`, `open:`, `verdict: pass|fail`, `reason:`, `keep: b<k>`, `Name:`, `Direction:`, `answer:`. Env AUTOPILOT_ HOME, CLAUDE, CLAUDE_FLAGS, PHONE_SHOT, RUN_AGENT, POLL, RUN_DIR, JOB, ROUND, PHASE, SH. autopilot.sh's comment block is the help text until ap2718 is replaced.
- judge-loop: path and name (the guard counts commands naming it; agents/worker.md:51-54, USAGE.txt:37, SKILL.md, test/judge-loop.bats:6); exit 0/1/2; `refused: plans/PLAN.md has no "## Judged loop" section`, `check: missing: <path>` (exit 2); `check: clean`, `run check first`, `score `, `kept candidate`, `PASS`, `passed:`, `pass not confirmed`, `stopped: time limit, kept best`, `not judged`, `run round again`, `page: plans/loop/page.html, 2 round(s)`, `person anchors: r rejected, a accepted`, `no reference anchor`; the plan section's keys, `LOOP_OUT`, branches `loop/r<n>-c<k>`, plans/loop/ files and column order, prompt section names and the OVERALL/FAULT/CLAIM reply format.
- Documents that follow the split: AGENTS.md, ARCHITECTURE.md (two skill rows), docs/report-style.md:3, the comment above `rows` in md2screens.py, CHANGELOG.md.

Before the split, record the output of `--help`, each refusal and `status`, and compare after it.

## Already good

Atomic `write`/`save`, state worked out again from files, a cap and a group kill on each session, judges side by side in neutral folders, `Stop` in jl, the small pure helpers, the `sys.path[0]` protection, autopilot.sh. ruff found no unused import or undefined name.

## Unverified

J3 to J7 in a real run (read only). Whether other projects hold runs made by older versions. judge-loop's real start time after the split (time `judge-loop.py status` before and after).
