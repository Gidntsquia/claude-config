# Spec: restore-sessions brings back every session that was open, says little, asks rarely, and continues the work

## Ask

First message: "Now I want to fix the issues with restore-sessions-- I've been annoyed with it in my own usage. I want the planner to read the session logs."

- Which of the found faults annoyed you: "Sessions left out, The assistant's own pane, False FAILs in the report, The yes/no question every run, There’s way too much text given to me. There’s always 10+ sessions skipped, which is too much info. For option 3, it was because I started working in those boxes, which was no issue at all"
- Which sessions come back without asking: "Open at stop, plus recent ones offered"
- The pane the restore is typed in: "Only when I say so"
- How you would tell it is right: "My next real restart only"
- What the restore shows: "One line each, skipped as a count"
- When it asks: "Only above a size"
- A session that was in the middle of work: "Summary, then Continue"
- The sessions that turned into fresh workers after a restore (Dec 13, Dec 20): "That was me"

Open: none.

## What to build

"Now I want to fix the issues with restore-sessions-- I've been annoyed with it in my own usage. I want the planner to read the session logs.": change the `/restore-sessions` skill so that, after a restart, every session that was open comes back without the user correcting it, in a few lines of text, with no false failure and with interrupted work continued.

## Done when

1. After a real restart with 8 or fewer sessions open, the user types `/restore-sessions` and every one of them is back, several in one repo and those started in a `plans/` folder included, with no question asked and nothing for him to add (R1–R4, R10).
2. What he reads is one line per reopened session, at most 5 recent ones he could add, and one count of the rest (R11–R13).
3. No problem line appears for a session he is already typing in or has replaced with a worker (R7–R9).
4. Sessions that were stopped mid-task are working again without him typing, and none sits on the summary menu (R14–R16).
5. The pane he typed the restore in is where it was, and no window has more than 4 panes (R5, R6).

## Facts

Research ran before round 1, because the first message asked for the session logs to be read and an EVAL existed, and once more after round 1 for two gaps; tier `repo`, 7 researchers, 2026-12-20 1:22–1:30 PM ET.

- 11 real uses, Dec 6–20, 10 typed inside an assistant session; 4 ended in a correction such as "One session is missing. My claude config one": `plans/research/restore-sessions-real-uses.md`, "Each use" and "The user's words".
- Sessions are dropped by `TEMPORARY_FOLDER` (`skills/restore-sessions/scripts/choose_sessions.py:13`), by newest-per-repo (`choose_sessions.py:77-102`), and `keep <id>` is refused for a session outside the plan: `plans/research/restore-sessions-code.md`, "Finding and choosing".
- 15 of 27 reports hold a FAIL; in 6 every FAIL was false and in 3 more the pane held a worker the user had started: `plans/research/restore-sessions-run-reports.md`, "Which FAILs were false".
- The check sleeps 12 s and reads `capture-pane` text; seven ways it fails a session that is back: `plans/research/restore-sessions-code.md`, "The check, and its false FAILs". EVAL item 4's cause was never confirmed: `plans/research/restore-sessions-history-and-notes.md`, "The false failure".
- `~/.claude/sessions/<pid>.json` holds `sessionId`, `tmux` (pane id), `status`, `name`; a resume keeps the session ID, agent and auto mode; the file is deleted when the process exits; a resumed process starts within 1 s: `plans/research/restore-sessions-replaced-after-resume.md`, "What a resume keeps" and "Timing".
- Skipped rows run 5 to 274 a run against 1 to 3 reopened; the wait on the yes/no answer is the largest part of a restore, median about 50 s: `plans/research/restore-sessions-run-reports.md`, "Run table" and "Where the time goes".
- The restoring session's pane was moved to a 5th place by the pet swap on Dec 17, 19 and 20: `plans/research/restore-sessions-run-reports.md`, "The last run".
- Claude Code 2.1.353 restores only background sessions by itself, not tmux panes: `plans/research/restore-sessions-claude-code-resume.md`, "No built-in restore for terminal sessions".
- Unverified: which key answers the menu "1. Resume from summary (instant, recommended)"; no run has pressed one (the Dec 12 capture shows the cursor `❯` on option 1). R14 builds both outcomes.
- Unverified: how long a resumed session takes to reach `status` idle (`statusUpdatedAt` was overwritten before it could be read). R15 builds both outcomes.

## Requirements

Parts from: "Sessions left out, The assistant's own pane, False FAILs in the report, The yes/no question every run, There’s way too much text given to me."

### A. Sessions left out: serves done-check 1

1. (user, "Open at stop, plus recent ones offered") A session is "open at the stop" when its process file in `~/.claude/sessions/` was left behind by a dead process and written since the previous boot. Every such session is reopened, whatever its folder and however many share a git repo; the `plans|experiments|evals` folder rule and the newest-per-repo rule are removed.
2. (default) Still not reopened and not offered: headless runs, sessions with no Claude reply, earlier `/restore-sessions` runs, sessions ended with `/exit`, sessions whose folder is gone, sessions already running (assumed: these never were a session the user asked for, except by name, which R4 covers).
3. (user, "plus recent ones offered") Interactive sessions with a reply that ended in the 24 hours before the stop without a process file are "recent": the 5 newest are offered (R12), none is reopened unasked.
4. (default) `keep <id>` and words after the command naming a project or agent ("also the brawl helper worker") add any session whose transcript exists and whose folder exists, whenever it ended; the newest match wins. A name matching nothing gives the line `not found: <words>`.

### B. The assistant's own pane: serves done-check 5

5. (user, "Only when I say so") The pane the restore is typed in is never moved or swapped and counts as one of its window's 4 panes; no window ends with more than 4. Only when the typed words ask for it ("and remove this session", "close this assistant session") does that session exit after its last line, leaving a shell.
6. (default) A session whose agent is `assistant` is not reopened when the restore is typed in an assistant session; it counts among the recent ones (assumed from "i only want 1 assistant session").

### C. False FAILs: serves done-check 3

7. (default, research) A reopened session is back when a process file has its session ID and its planned pane, looked for every 0.5 s for up to 15 s after the keys; the fixed 12 s sleep goes. `evals/e2e.sh` uses the same test.
8. (user, "it was because I started working in those boxes, which was no issue at all") Text in the input box, a queued message, a busy session, a differing label, model or mode are never a problem and print nothing.
9. (user, "That was me") A pane that holds a different live Claude session is shown on that session's line as `now <name>`, with no warning. A pane with no Claude process after 15 s is the one problem: `not back: <project> <agent> (<reason>)`, the reason being the screen's "No conversation found", trust question or shell prompt.

### D. The yes/no question: serves done-check 1

10. (user, "Only above a size") With 8 or fewer sessions to reopen, no question is asked: finding, planning and reopening run straight through, typed words applied first. With more than 8, one question lists them one line each with Yes / Change something / No. The stop-time question stays for when no stop time is found.

### E. Too much text: serves done-check 2

11. (user, "One line each, skipped as a count") The model's whole output for a restore is the `stop at` line and the closing lines; `SKILL.md` tells it to print nothing else and to paste the closing lines as written.
12. (user) Closing lines, in order: one per reopened session, `<project> <agent> → <window>.<pane>` plus `, continued` or `, now <name>` where they apply; then `recent, say "also <name>": ` with up to 5 names, left out when there are none; then `<N> others not reopened`, left out at 0; then any problem lines.
13. (default) The screenshot step and the report's pane table, check evidence and "Not reopened" list leave the message; `report.md` in the run folder keeps the full detail and is not named (assumed: the user judges by looking at his windows).

### F. Mid-task sessions: serves done-check 4

14. (user, "Summary, then Continue") When a reopened session's screen shows "Resume from summary", Enter is sent to it. If the menu still shows 2 s later: `1` is sent; else nothing more. If it still shows after that: problem line `blocked on the summary menu: <project> <agent>`.
15. (user) Each reopened session marked mid-task in `candidates.tsv` gets `Continue` and Enter once its process file says `idle`. If it is not idle within 60 s of the keys (120 s after a summary): the line ends `, mid-task, not continued`; else `, continued`.
16. (default) `Continue` is never typed into a session whose input box holds text, whose status is busy, or whose pane holds a different session (assumed: the user is already working there).

also, built after the above: the duplicate resume-line and shell-screen code named in `plans/research/restore-sessions-code.md` "Sizes and leftovers" becomes one each; `SKILL.md:41-42` stops saying `name` is filtered on.

## Constraints

- The repo's stack: `apply.sh` in bash that runs under bash 3.2; the rest Python standard library behind the `.sh` wrappers (`python3 -I`); tmux; no new dependency.
- Kept as callers and tests read them: script names, `candidates.tsv` columns (new ones go at the end), exit 3 for a refused correction, the `--fix` grammar, the `RS_*` variables, no tmux kill command.
- `settings.json` is the user's to edit; the skill stays `user-invocable-only`.
- `test/run` ends `PASS <n> tests`; the test in `test/skills.bats` is extended, `test/ceiling.txt` is unchanged; a `CHANGELOG.md` line under `## Unreleased`; `./install.sh --check` passes.

## Acceptance criteria

- [ ] Done 1 / R1–R4: on the fixture, two sessions in one repo and one started in a `plans/` folder, each with a left-behind process file, are all in `plan.tsv`; `keep <id>` of a session ended two days earlier is accepted.
- [ ] Done 1 / R10: `evals/e2e.sh skill` with 4 sessions reaches the closing lines with no AskUserQuestion in the transcript; a fixture of 9 sessions makes `SKILL.md`'s rule ask once.
- [ ] Done 5 / R5, R6: in the e2e run the pane that ran the skill keeps its pane index and `tmux list-panes` shows at most 4 panes per window.
- [ ] Done 3 / R7–R9: in the e2e run, text typed into one resumed session's box and a second session replaced by `claude --agent worker` give no problem line, the second reading `now <name>`; a pane left at a shell gives `not back:`.
- [ ] Done 2 / R11–R13: the closing lines of the e2e run are counted: one per reopened session, at most one `recent` line, at most one `others not reopened` line, nothing else.
- [ ] Done 4 / R14–R16: in the e2e run a session stopped mid-task ends with `, continued` and its transcript has a new `Continue` turn; one with text in its box has none.
- [ ] Done 1–5, the user's: after his next real restart the user types `/restore-sessions` and says whether all five done-checks held; the evaluator asks him.
- [ ] `test/run` ends `PASS <n> tests` with the ceiling unchanged.
