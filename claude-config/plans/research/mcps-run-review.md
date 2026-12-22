# Review of unattended run 1206-ebd5 (mcps-assignment-creator)

Researched 2026-12-07, 12:28–12:33 AM ET, by four researcher subagents, from the run's files
(`/home/jaxon/files/mcps-assignment-creator/plans/auto/1206-ebd5/`) and the session logs under
`~/.claude/projects/`. Nothing here was changed in either repo.

## The report

- 20 screens (not 19): 1 verdict, 13 criteria (c1–c13), "Why b3 was kept", 3 Assumed, Not done, Rounds and time.
  29–76 words each; the lower half of each 780x1688 picture is blank.
- Nearly every content line is cut mid-sentence with "…" by `clip()` (autopilot.py line 108, 56 characters),
  which the layout test forces (`test/machine/autopilot-report.bats` lines 13–44: 4–7 lines a screen, 60 characters
  a line). Screens 9–12 start with the same cut line and cannot be told apart.
- All report text is assembled by `screens()` (autopilot.py 1117–1192) and written by `cmd_report()` (1195–1228).
  Verdict and rounds/time: computed from `state.json` and `results/`. Criterion screens: the director's criterion text
  and check command, clipped, plus the last line of the check's output. Why kept: the judge's free text. Assumed:
  builders' free-text lines in `ASSUMED.md`. The checkers' findings (`checks/*.md`) are never read.
- No model invented anything. The nonsense has two causes: clipping, and the wrong inputs (pasted command tails and
  free text from discarded builds in; checker findings out).

Lines that mislead:

- "Out: b1 (fail), b2 (fail)": b2 passed all 13 commands and was failed by its checker for two print-layout bugs
  (`checks/b2.r1.md` 40–51); the report gives no reason.
- 8 of 14 Assumed lines come from the discarded builds and name files that are not on main
  (`tools/md_export.py`, `tools/mdexport.py`; main has `tools/export.py` using pandoc).
- "Last output" lines are worktree paths or unrelated export lines; c7 and c13 show "none".
- "Not done: none / Nothing waits for you", while the Gemini steps are untested (README line 49), the IKA-RA policy
  PDF returned 404, and the checker noted a cut-off rubric column (`checks/b3.r1.md` line 51).
- True lines: commit e34c534 on main, 1 round, 2 h 30 min, 9:39 PM to 12:09 AM.

The orchestrator's closing message was the three lines its file asks for, 14 s after the report was built; when the
user asked to see the report it opened `REPORT.md` in Firefox, which is what the user read.

## The process

Effective:

- Three parallel builders gave a real choice: b1 lost on a chance-dependent check, b2 on layout, b3 passed.
- The checkers found real defects (b2's `break-after: avoid` at `md_export.py:154`) and invented nothing in the two
  claims spot-checked.
- Commands-first checking skipped a checker session for b1.
- Merge, checks on main and the report took 4 minutes (12:06–12:10 AM).

Worked as intended:

- The orchestrator followed its table, asked nothing, recorded no assumption and hit no refusal or usage limit.
- One passer was kept without a judge; the merge passed 13 of 13 on main; cleanup removed the worktrees and kept
  the branches.
- Models matched the frontmatter: director Fable 5.2, orchestrator Sonnet 5.5, builders and checkers Opus 5.5.

Did not work:

- The start needed the user twice: the auto-mode classifier refused `autopilot.sh start --builders 3` (9:36 PM,
  approved 9:39 PM), and the director scheduled the orchestrator for 12 AM, so the run idled 9:39–11:40 PM until
  the user ran `/compact` and said "Start it now".
- Weak checks: c8–c11 only test that an export ran and a file exists; c12 only that `key.html` exists; c13 is four
  greps of the README. c3–c5 call the model, so the result varies from run to run (b1 failed on a 31-word stem,
  limit 30).
- The planned kill-one-builder test did not happen (restarts 0) and the judge never ran.
- `pdftoppm` is missing on the machine (3 errors); headless Chromium exited 1 in both checker sessions.

The director asked 17 questions over 7 menus (9:04–9:28 PM).

## Cost and wall time

| session | model | ET | wall min | cache-write | cache-read | output | recorded $ |
|---|---|---|---|---|---|---|---|
| director | Fable 5.2 | 9:04 PM–11:40 PM | 156.8 (about 36 active) | 116,984 | 1,757,942 | 41,379 | none |
| orchestrator | Sonnet 5.5 | 11:40 PM–12:19 AM | 38.8 | 53,247 | 454,573 | 4,667 | none |
| b1 (failed) | Opus 5.5 | 11:41 PM–12:00 AM | 20.0 | 142,225 | 3,488,324 | 78,797 | 3.45 |
| b2 (failed) | Opus 5.5 | 11:41 PM–12:00 AM | 19.3 | 159,484 | 5,624,333 | 76,387 | 3.97 |
| b3 (kept) | Opus 5.5 | 11:41 PM–11:59 PM | 18.0 | 126,315 | 3,017,242 | 66,777 | 3.00 |
| checker of b2 | Opus 5.5 | 12:02–12:05 AM | 3.0 | 102,326 | 1,573,272 | 10,118 | 1.34 |
| checker of b3 | Opus 5.5 | 12:01–12:04 AM | 2.6 | 106,925 | 1,539,002 | 10,004 | 1.36 |
| b1 checks, judge, merge | no model | | about 7 | | | | |

- Total about 18.55 M tokens (17.45 M of them cache reads); $13.12 recorded, for the headless jobs only
  (`total_cost_usd` in the `result` line of `logs/*.log`). Interactive sessions record no cost.
- Wall time 9:04 PM–12:19 AM, 3 h 15 min: director questions 35 min (about 25 waiting on answers), idle 2 h 01 min,
  building 19 min, checking 7 min, merge 3 min, report 1 min. The builders ran side by side.
- The two discarded builds and b2's checker: 11.26 M tokens (61%), $8.76 of $13.12 (67%).
- The orchestrator used 0.51 M tokens (2.8%); its largest step was reading the 20 report pictures.
- autopilot records `created`, `started`, `finished`, `restarts`, `history` and seconds per check. It records no
  tokens, cost, model or per-job duration, and its "Run time" (2 h 29 min) counts the 2 h scheduled wait.

## The merged app

A Claude skill (also packaged for Gemini) in `skill/mcps-science-assignment/`: a teacher types a one-line request
and gets `handout.md` and `key.md`; `tools/export.sh` makes `.html` and `.docx` with pandoc. One assignment:
`tools/ask.sh "<request>"` (runs `claude -p`); the four test requests: `sh tools/generate.sh out/eval`. It needs a
signed-in `claude`, no API key. `samples/{g6-practice,g7-lab,g7-quiz,g8-cer}/` each hold request, reply, handout and
key from one real run. The old report's pictures were of these saved samples; nothing made a new assignment at
report time.

## Ways to show the app working

- A. Fresh demo at report time: one new request run through the merged result; its output becomes screens.
- B. Left open on the desktop: `win-app.sh firefox` for pages, `term-open.sh` for a typed command.
- C. A demo command every build ships, run by the checker.
- D. A gallery page: request, then the output it produced, per sample; also sent as phone screens.
- E. Hand-off to the evaluator agent, which walks the user through real output and records a verdict.

The user picked D and E. Tools already in claude-config: `win-app.sh`, `file-page.sh`, `term-open.sh`,
`phone-shot.sh` (390x844 pictures), the evaluator's phone mode (`agents/evaluator.md` 25, 132), and the `screen`
field that `autopilot.py check` captures (lines 228–317).

## Proof run inputs

- Idea sentence, as the user gave it: "I want to make a middle school assignment creator that makes assignments for
  science classes in accordance with MCPS (montgomery county public schools) policies".
- The user's old answers to the director: quoted in
  `/home/jaxon/files/mcps-assignment-creator/plans/auto/1206-ebd5/DIRECTIVE.md`; the menus and answers themselves
  are in `~/.claude/projects/-home-jaxon-files-mcps-assignment-creator/9a505fa5-32bd-4b19-8ef2-e7466783bea5.jsonl`
  (17 questions over 7 menus).
- Baseline figures of run 1206-ebd5: wall 3 h 15 min; asking 35 min; waiting 2 h 01 min; working 29 min
  (11:40 PM to 12:09 AM); 18.55 M tokens; $13.12 recorded (builders and checkers only); 3 builds started, 0 stopped,
  1 kept.
- Allow rule for the user to add to `settings.json` himself (a Claude session cannot edit that file):
  `Bash(~/.claude/skills/autopilot/scripts/autopilot.sh:*)`. The permission classifier refused
  `autopilot.sh start --builders 3` at 9:36 PM ET on 2026-12-06 until he approved it.
- Proof folder (planner's default): `/home/jaxon/files/mcps-assignment-creator-2`.

## Agent definition guidance

Checked 12:32–12:33 AM ET against the pages `docs/agent-style.md` cites (the file was last committed 2026-11-27).

- Frontmatter in `agents/*.md` is all valid. `model` takes sonnet, opus, haiku, fable, a full id or inherit;
  `effort` takes low, medium, high, xhigh or max.
- Rules 1–6, 9, 10, 11 and 13: quotes still on their pages. Rules 7 and 8: their quotes are gone from
  https://code.claude.com/docs/en/best-practices (rewritten). https://code.claude.com/docs/en/memory still says
  "Longer files consume more context and reduce adherence".

Six additions:

1. State `effort` in every agent; medium for Opus and Sonnet agents under 30 minutes. Re-checked 12:42 AM ET: the
   line "`high` suits ... long unattended runs" is for Fable 5.2 only. For Opus 5.5: "Start at `medium`, the
   default" (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5);
   the effort page puts "long-running" at "over 30 minutes" (https://platform.claude.com/docs/en/build-with-claude/effort);
   a subagent on another model than the session's takes no session level, "set the `effort` field"
   (https://code.claude.com/docs/en/sub-agents). The builders ran 18–20 minutes, so no effort in `agents/` changes.
2. Agents at low or medium effort get a finish-the-task line: "The model is more likely to stop early at lower
   effort levels" (same page).
3. A prohibition is written with its exception and scope: "The model treats an instruction that contains 'never'
   as absolute" (same page).
4. A checker or judge reviews against the plan from a fresh context and skips style: "A reviewer that's asked to
   find problems will always find *something*" (https://code.claude.com/docs/en/best-practices).
5. Final reports and hand-offs stand alone: "Write for an intelligent but low-context reader" (fable-5-2 page).
6. Standing "delegate" lines in agent files are reviewed (fable-5-2 page).

Anthropic gives no rule for which role gets which model; the closest line is "Early testers had good results with
Claude Fable 5.2 as the planner and orchestrator for other models" (fable-5-2 page).
