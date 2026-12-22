# Spec: A first real run of the unattended workflow: a ready project folder, a start sheet, and the director started in this pane

## Ask
"I want to go back a few plans to the new more autonomous workflow. I want to test it out myself"
- What the plan produces: "I want to start it up and test it on an idea of my choosing". Reading offered (nothing in the workflow is changed; a worker sets up a new empty project folder and a one-page start sheet); answer: "Start the director for me".
- The idea: "I want to make a middle school assignment creator that makes assignments for science classes in accordance with MCPS (montgomery county public schools) policies". Reading confirmed ("Yes, that reading"): this is the idea the user gives the director; the unattended workflow builds it in a new repo separate from claude-config; the director, not this plan, asks its details and success criteria.
- Spend: "3 builders, no cap"
- Proof the trial worked: "No question after the start", "Report screens match the repo", "A killed builder recovers", "Real run time and rounds"

## What to build
"I want to go back a few plans to the new more autonomous workflow. I want to test it out myself" The purpose: the user lands in the director's menus in a new project folder, ready to "start it up and test it on an idea of my choosing", with one sheet that tells him how to see each of his four proofs.

## Done when
1. The pane the worker ran in shows `claude --agent director` running in `/home/jaxon/files/mcps-assignment-creator`, and its first step is not `refused:` (R1–R5).
2. The start sheet is open in Firefox before the director starts, and holds the idea sentence and "3 builders, no cap" (R6–R8).
3. For each of the four proofs the sheet gives what to do and what a pass looks like, each in at most 4 lines (R9–R12).
4. `git status --short` in claude-config shows no change to any tracked file (R13).

## Facts
Research ran after round 2, because the folder's state, the start command and the guard decide what the worker sets up; tier repo. Headings are in `plans/research/unattended-trial.md`.
- The director refuses a non-repo, a repo with no commit and a dirty tree; the branch name is free: "What the director needs from the folder".
- `run-agent.sh director --cwd <dir>` starts it in the calling pane; the dir must exist: "Starting the director through run-agent".
- `status`, `report`, `cleanup` and where screens land: "Subcommands by hand".
- A builder's pid file is under `plans/auto/<run-id>/jobs/`; restart follows `exited`: "Finding and killing a builder".
- Default 3 builders on `opus`, no cap unless `AUTOPILOT_CLAUDE_FLAGS` is set: "Builders, model, flags".
- The two 12-05 sample runs used real sessions, about $0.35 each on a tiny project: "Earlier runs were real".
- Unverified: `./install.sh --check` (not run by the researcher; the links exist by `ls -l`); both outcomes built: requirement 1.
- Unverified: whether the usage guard's session count blocks a third builder started by autopilot (no launch made); both outcomes built: requirement 8.

## Requirements
Parts from: "Start the director for me" and "I want to start it up and test it on an idea of my choosing"

A. Start the director: serves done-check 1
1. (default) `./install.sh --check` is run in claude-config. If it prints a `FAIL` line: `./install.sh` is run once, then the check again; else: nothing is installed.
2. (user, "a new repo separate from claude-config") `/home/jaxon/files/mcps-assignment-creator` (name assumed) is created with `git init`, branch `main`.
3. (default) Its one commit holds only `README.md`, one line: `# MCPS assignment creator`. The tree is clean afterwards. The idea sentence is not in the repo.
4. (user, "Start the director for me") The worker's last action, after its notes are written, is `~/.claude/skills/run-agent/scripts/run-agent.sh director --cwd "/home/jaxon/files/mcps-assignment-creator"`, with no prompt and `AUTOPILOT_CLAUDE_FLAGS` unset.
5. (default) If that command prints an error instead of starting: the worker's final message gives it and the line `cd /home/jaxon/files/mcps-assignment-creator && claude --agent director`; else: nothing more is printed.

B. The start sheet: serves done-checks 2 and 3
6. (default) `plans/trial/START.md` in claude-config (path assumed), at most 45 lines, is opened in Firefox as a file page before R4.
7. (user, "Yes, that reading") Its first block is the idea sentence, word for word, in quotation marks, headed "Give the director this".
8. (user, "3 builders, no cap") It says: pick "3 (Recommended)" at the builders menu; no cap is set. If a builder launch prints `blocked by usage-guard`: run `guard allow 2h` in the project; else: nothing to do.
9. (user, "No question after the start") Proof 1: after the director hands the pane to the orchestrator, no menu appears until the report; a pass is zero questions.
10. (user, "A killed builder recovers") Proof 2: one copyable command that kills builder b1 from its pid file under `plans/auto/<run-id>/jobs/`, then `autopilot.sh status --run <id>`; a pass is `exited`, a restart, and a finished run.
11. (user, "Report screens match the repo") Proof 3: where the screens and `REPORT.md` are; `git log --oneline -3` on `main` shows the merge the report names; each check command from `plans/auto/<run-id>/criteria.json`, run by hand, passes.
12. (user, "Real run time and rounds") Proof 4: note the clock at start and at the merge; a pass is the report's run time within 2 minutes of it (assumed), and three `claude -p … --agent builder` processes in `pgrep -af` mid-run.

C. Workflow untouched: serves done-check 4
13. (user reading, "nothing in the workflow is changed") No tracked file in claude-config changes; no test is added and `test/run` is not run.

also, built after the above: the sheet's last lines give `autopilot.sh report --run <id>` and `cleanup --run <id>`, and say a usage limit shows as `waiting` and resumes by itself.

## Constraints
- Stack: bash and git only; no new code, no agent or skill file edited.
- The worker starts no builder, orchestrator or headless `claude` itself; only R4's director.
- No push, tag or release; nothing committed in claude-config.
- Clock times in the sheet are US Eastern.

## Acceptance criteria
- [ ] Done 1 / R1–R3: `git -C /home/jaxon/files/mcps-assignment-creator log --oneline` shows one commit; `git status --short` there is empty.
- [ ] Done 1 / R4–R5: the pane shows the director's first menu in that folder, no `refused:` line.
- [ ] Done 2 / R6–R8: the sheet is open in Firefox; its first block matches the idea sentence character for character.
- [ ] Done 3 / R9–R12: four proof blocks, each at most 4 lines; the kill command names a path under `plans/auto/`.
- [ ] Done 4 / R13: `git status --short` in claude-config is empty.
