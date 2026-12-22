# Start sheet: first unattended run

## Give the director this
"I want to make a middle school assignment creator that makes assignments for science classes in accordance with MCPS (montgomery county public schools) policies"

Project folder: `/home/jaxon/files/mcps-assignment-creator` (branch `main`, one commit, clean).
The director starts in your pane; paste the sentence above, then answer its questions (details, success criteria).

## Builders and spend: 3 builders, no cap
- At the builders menu pick **3 (Recommended)**. No cap is set (`AUTOPILOT_CLAUDE_FLAGS` is unset).
- If a builder launch prints `blocked by usage-guard`: run `guard allow 2h` in the project; else nothing to do.

In the commands below, `<id>` is the run id the director prints (like `1206-ab12`); run them in the project folder.
`ap=~/.claude/skills/autopilot/scripts/autopilot.sh`

## Proof 1: No question after the start
- Do: answer the director's menus up to the start; after it hands the pane to the orchestrator, only watch.
- Pass: zero questions or menus appear until the report.

## Proof 2: A killed builder recovers
- Do, while builders run (in a second terminal, in the project folder):
  `kill -- -"$(cat plans/auto/<id>/jobs/b1.r1.pid)"; $ap status --run <id>`
- Pass: status shows `b1 exited`, the orchestrator restarts b1 (`launch 1 --restart`), and the run still finishes.

## Proof 3: Report screens match the repo
- Where: screens `plans/auto/<id>/report/01.png`... (list in `report/screens.txt`); text in `plans/auto/<id>/REPORT.md`.
- Pass: `git log --oneline -3` on `main` shows the merge commit the report names,
  and each `"check"` command in `plans/auto/<id>/criteria.json`, run by hand in the project, passes.

## Proof 4: Real run time and rounds
- Do: note the clock (ET) at the start and at the merge; mid-run run `pgrep -af -- '--agent builder'`.
- Pass: the report's "Run time" is within 2 minutes of your clock, and pgrep lists three `claude -p ... --agent builder`.

## Afterwards
- Report again: `$ap report --run <id>`. Remove worktrees: `$ap cleanup --run <id>` (branches stay).
- A usage limit shows as `waiting` in status; the run resumes by itself after the reset.
