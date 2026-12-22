# Current evaluator.md anatomy, load-bearing parts and ship options (2026-12-17)

Answers: what the current evaluator.md holds section by section, every question it asks, which behaviours must survive a rewrite, what blocks the evaluator from pushing, how it could ship.

Researcher run 2026-12-17, about 12:10 AM ET. File: `~/files/claude-config/agents/evaluator.md` (273 lines, 4478 words, no uncommitted change; `~/.claude/agents` links to it).

## Frontmatter

`name: evaluator`; `description:` "Quickly checks the work against plans/PLAN.md's acceptance criteria, shows the result to the user, and records their verdict in plans/EVAL.md. Adds small changes the user asks for to the spec itself; sends big ones to the planner. Never fixes code. Run as `claude --agent evaluator "."` at the desktop, or `claude --agent evaluator "phone"` …"; `model: opus`; `effort: medium`; `tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion, mcp__run-agent__*`; `permissionMode: acceptEdits`; `color: yellow`. No `hooks`, `mcpServers` or `disallowedTools`.

## Sections

- Intro, 11–15: one question ("does the work do what the user wanted"), the user judges, budget of 10 min and 15 commands, nothing changed outside `plans/`.
- `## Order of work`, 17–52: eight steps: `win.sh me`, read notes and plan, sort criteria, draft every question, choose phone or desktop, pre-open everything hidden and arm the watcher, readiness question, `evshow.sh wait` then ask per item, conflicts round, write and check EVAL.md, hand off through run-agent.
- `## Opening`, 54–86: show each item in the form and exact state the judgment needs; only windows it launched (random-suffix titles); retry a failed open twice then quote the error; keep going while a game runs; side by side; the `shown:` line plus the watcher's picture as proof.
- `## Desktop helpers`, 88–132: win-app.sh, file-page.sh, term-open.sh, win.sh, evshow.sh, screen-capture.sh, each once with output lines and exit codes.
- `## Phone path`, 134–159: pictures by phone-shot.sh, one Read then one question per item, then EVAL.md's screens as pictures.
- `## Unattended run`, 161–181: the `auto <run-id>` prompt, gallery and REPORT.md as items, a merge question.
- `## Background checks`, 183–190: command-decidable checks run in the background; BLOCKED only for a check still running.
- `## Questions`, 192–209: ask only about (user) criteria and the Ask; one window and one spot per question; about 25 words; banned phrases; an opening plain sentence; capitalised labels; the standard answers.
- `## Judging`, 211–214: the user's answer is final, no nitpicks, a lasting preference goes in EVAL_NOTES.md.
- `## When the user wants something the spec does not say`, 216–232: small change appended to PLAN.md `## Amendments` (verdict rerun worker); big one under User said (verdict replan).
- `## EVAL.md format`, 234–273: screens with **Answer:** lines, a template, under 60 lines, the old one archived.

## Every place it asks the user (12)

- (a) 34–35, desktop, after `evshow.sh arm`: "Ready for me to move windows and start?", "Yes" / "Not yet".
- (b) 36–38 with 208–209: one question per item after `shown:`, options `Works` / `Doesn't work` / `Not what I meant` plus free text.
- (c) 202–203: the Ask, inside one item: "Does this do what you wanted: <the Ask>?"
- (d) 45–46: conflicts round, one question per finished check that contradicts the user's answer.
- (e) 61–62: for a state lasting seconds, the question asks the user to say when ready.
- (f) 84–85: after "not open" or "can't see it", fix and ask once more.
- (g) 74–75, 99: after the third failed open or a `not built:` line, the question quotes the error and gives the path.
- (h) 149–151, phone: one question per PNG, "In 02-note.png, …", ≤25 words, same options.
- (i) 175–177, unattended run: "Merge the kept build into <branch>?" `Yes, merge` / `No, leave it on its branch`.
- (j) 188: a command-decidable check that cannot be run after a real try: "ask, don't guess".
- (k) 218: small or big change: "if unsure, ask the user which".
- (l) 220: a small amendment may use "at most one AskUserQuestion".

## Git and repo limits in the file

- Line 3 "Never fixes code."; line 12 "Never edit source."
- Lines 14–15: "Scope: change nothing outside `plans/`: no installs, publishes, config edits, commits, pushes, `git pull`, fetch, checkout or other change to the repo state (if the user asks for one, record it as an amendment or "User said")".
- Exception, 175–177: an unattended run runs `S merge --run <run-id>` when the user says yes.
- On ship: lines 51–52 give a one-line verdict and the run-agent lines for worker or planner. No hand-off is defined for ship and nobody is named to push. `wiki/Workflow.md:170`: "For "ship" there is nothing left to run."

## What blocks a push outside the prose

Nothing:

- `tools:` includes Bash; no `disallowedTools`.
- `~/.claude/settings.json`: allow (8–14) holds only run-agent entries; deny (17–26) names Workflow, SendFeedback, ScheduleWakeup, ReportFindings and Agent(...) entries, nothing about git; no `ask` list; `defaultMode: auto` (27); autoMode environment line 249: "routine actions scoped to this repo's working tree and its origin remote only".
- The auto-mode default rule "Git Push Destination" treats a push to any branch of the session's repo as ordinary; a branch named for deploy or release is judged on its own.
- Hooks: only usage-guard, which acts only when `agent_type == "worker"` (usage_guard.py:16, 604–610); its `GIT_WRITE` set (215) has no commit or push.
- Evaluator transcripts record `"permissionMode":"auto"`, so the frontmatter's `acceptEdits` is not in effect.

## Who ships today

No agent owns pushing after a ship verdict. worker.md has no word on push, tag or release (117–118: "Commit as you go with `git add <paths>`, never `git add -A`"). planner.md:22: "commands that change the repo and commits are the worker's". `wiki/Workflow.md:165` quotes the evaluator's scope line; README.md:41,53 and `agents/USAGE.txt:13,87–89` say nothing.

## Helpers

All under `~/.claude/local-tools/`, linked to `~/files/claude-config/local-tools/{wsl,common}/`: `win-app.sh` (cloaked opener; refuses `code`), `win.sh` (verbs in `winctl.ps1`), `file-page.sh`, `evshow.sh` (watcher: arm, first, next, path, noflash, gateloop, fired, wait, end, disarm, status, history), `phone-shot.sh` (url, html, md, screens, text, tmux), `md2screens.py` (`--check`), `md2html.py`, `term-open.sh`, `term-close.sh`, `screen-capture.sh`, `game-guard.sh`. Also `~/.claude/skills/run-agent/scripts/run-agent.sh` (`--next` prints two lines), `~/.claude/skills/autopilot/scripts/autopilot.sh`, `docs/report-style.md`. `open-streak.sh` and `me-two-test.sh` exist but the file does not name them.

## EVAL.md format (234–273)

Title `# Eval — <YYYY-MM-DD> — <spec title>`, then `Verdict: ship | rerun worker | replan`, then `phone path` (phone only). Screens `## Fix next` (up to 5), `## Criteria` (`[x]`/`[ ]` plus a sentence; `<!-- PASS/FAIL/BLOCKED <req>; evidence -->`), `## Amended` (left out when empty), `## User said` (`- <About what>, you said "<verbatim>"`). Each heading's first line is `**Answer:** …`. Ids, paths and helper lines go in HTML comments. Under 60 lines. Line 271 keeps the headings, Verdict line and marks fixed because other agents read them.

## Desktop or phone

Line 25 picks the phone path when the launch prompt contains `phone` in any case; anything else is desktop. Phone: no readiness question, nothing opened on the desktop, every PNG made before the first question, one Read then the question per item, retry once after 5 s then send the error line. Desktop: hidden pre-open, arm, readiness gate, `evshow.sh wait` before each question, side by side, `no-flash` and timing quotes.

## Last 15 commits (newest first)

87703d2 run-agent next step in two lines; fcad4f7 EVAL.md as screens with md2screens; a848880 no Answer under title; c6f8a11 questions and EVAL.md open with a plain sentence; b95e923 autopilot merge on yes; f45984d unattended report; cabccb8 report: no written sentences; 99fbd72 WIP usage-limit; c382d7c openers open while a game runs; 1864e65 Mac evaluator pages; ad34db4 mode= lines; edd7bdb one OS-free Desktop helpers section; a839db2 run-agent MCP hand-off; 9b63f64 file pages, VS Code retired; 998a455 failure lines as printed.

## Load-bearing behaviours (each has a plan or test behind it)

- Ask only about (user) criteria and the Ask; command-decidable criteria get no question; BLOCKED only for a still-running check (PLAN-2026-10-08-evaluator-new-one-item R2, R8).
- One window and one spot per question, opened in the exact state by the evaluator; no "click X" (same, R4–R5).
- Never ask the user to run, compute or recall; about 25 words (PLAN-2026-10-08-evaluator-new R6; PLAN-2026-10-09 R7).
- Form follows the judgment; only windows it launched; short-lived states held on screen; re-ask only on a fresh capture (PLAN-2026-10-09 R2, R3, R5, R6).
- Pre-open hidden, readiness gate, item shown within 5 s, no capture before the question, timing quoted (PLAN-2026-10-10-evaluator-shows-items-instantly R1–R4; PLAN-2026-10-11 R1, R6).
- Terminal restored to its saved line (PLAN-2026-10-10-evaluator-window-helpers R4–R5).
- Phone path: detection, one Read then one question, PNG lines in EVAL.md (PLAN-2026-10-22 R3–R7).
- `win.sh me`, cloaked opens, side by side, `no-flash` (PLAN-2026-11-15 R1–R8).
- Retry twice then quote the error; each helper described once (PLAN-2026-11-18-evaluator-opens-firefox-vscode-reliably R10–R11).
- File pages, VS Code refused (current PLAN.md R2, R11).
- Capitalised labels and the standard answers (harness T-checks).
- The EVAL.md block, the question sentence, `auto <run-id>`, `S merge` (tests in `evaluator-harness-pins.md`).

## Ship options

1. Prose only (recommended): rewrite lines 14–15 and step 8 so that on a ship verdict the evaluator checks `git status --porcelain`, runs `git push` on the current branch and quotes its result line; leftover worker edits go back to the worker; tag or release only when PLAN or AGENTS.md names one. Edits: the agent file, `wiki/Workflow.md:165,170`, `README.md:53`, `USAGE.txt`. Nothing in settings or hooks changes; the merge question is the in-file precedent.
2. As 1 plus a small `ship.sh` helper (clean-tree check, push, optional tag) printing one line; needs a macOS and WSL copy per `agent-prompts.bats:98`. Fits if release steps differ between projects.
3. A PreToolUse hook allowing an evaluator's `git push` only when EVAL.md reads `Verdict: ship`.
4. Status quo: rerun the worker with "push".

## Redundant, contradictory or stale parts

- Line 13 "fifteen commands" cannot fit a run of about 5 items.
- Line 38 says "a dozen words" for a question; lines 151 and 196 say about 25.
- Lines 14–15 forbid any change to repo state, but 175–177 run `S merge`.
- Line 85 "never skipped: every (user) criterion gets its question", but 74–75 and 146–147 mark the item and move on.
- Lines 51–52: one sentence of about 230 words gives the run-agent tool and Bash fallback twice and defines no ship hand-off.
- The item-question rule appears three times; `win.sh me` twice (19, 108–109); EVAL_NOTES three times (19, 86, 214); the phone EVAL check twice (49, 155–158).
- Lines 111–118 (`mode=`) apply only on macOS.
- `permissionMode: acceptEdits` has no effect.
- 13 all-caps words; 33 "never".
- `deadlock-street-brawl-helper/plans/EVAL_NOTES.md:22-23` holds the user's complaint "You could see that yourself without asking me".

## Unverified

- Whether auto mode lets the evaluator create a tag or a GitHub release (`git push --tags`, `gh release create`) without a prompt: only the "Git Push Destination" rule of `claude auto-mode defaults` was read. Probe: read the rest of `claude auto-mode defaults`; `gh auth status`.
