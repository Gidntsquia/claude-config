# Spec: An unattended workflow: one start session, then parallel builds, self-checks, the best one merged

## Ask
"I want to add a new workflow that's separate from my planner/worker/evaluator one. I want it to be more independent at the cost of more token spend. This is so I can use it while still maintaining an active lifestyle. The current planner/worker/evaluator workflow is great. But, it requires that I keep a large amount of context on the project in my own mind, which isn't possible if the Claude project doesn't have my whole focus like when I'm out and about. I want to be able to spend some time at the beginning to nail down a specific and clear directive with success criteria, and then Claude makes the entire thing from start to finish, including checking to make sure it works properly. I also like the idea of running multiple workers in parallel and then only keeping the best one. Investigate online for the best way to do this, including official Anthropic sources and other individuals on github who have implemented similar things."
- Trust: "The system should check itself at various points. When I come back, there should be concise screens of information. Like information bites. Read through my session logs for when the evaluator has done this in the past." Reading confirmed ("Yes, that reading"): checks after each build, by a separate checker, and again after the merge; the final report is banner screens, verdict first, one finding of 5-8 short lines per screen.
- Pick best: "Option 1; I want it to be totally autonomous. I want the orchestrator agent at the top to make sure everything works and stays working smoothly" (option 1: "Checks first, then a judge"). Reading confirmed ("Yes, that reading"): builds that fail a success criterion are out, a judge keeps one of the rest, and the orchestrator starts the workers, notices a stalled or crashed one and restarts it, runs the checker and judge, merges, and never asks anything.
- When stuck: "Option 1; it needs to be totally autonomous except for my interaction at the beginning. I’m" (option 1: "Decide and log it"). Reading confirmed: "Yes, never contact me".
- End state: "Merged into main"
- Who's on top: "Agent on top, uses the script"
- Workers: "3, changeable at the start"
- Stop rule: "Option 4; we will decide if a cap is needed later. For now leave it out" (option 4: "Run until one passes"). Reading confirmed ("Yes, that reading"): no time, round or cost cap; it waits out usage-limit windows; the report shows rounds and hours used.
- Start: "New agent, runnable checks"

## What to build
"I want to add a new workflow that's separate from my planner/worker/evaluator one. I want it to be more independent at the cost of more token spend. This is so I can use it while still maintaining an active lifestyle. The current planner/worker/evaluator workflow is great. But, it requires that I keep a large amount of context on the project in my own mind, which isn't possible if the Claude project doesn't have my whole focus like when I'm out and about. I want to be able to spend some time at the beginning to nail down a specific and clear directive with success criteria, and then Claude makes the entire thing from start to finish, including checking to make sure it works properly. I also like the idea of running multiple workers in parallel and then only keeping the best one. Investigate online for the best way to do this, including official Anthropic sources and other individuals on github who have implemented similar things." The purpose: "totally autonomous except for my interaction at the beginning".

## Done when
1. The user runs `claude --agent director`, answers menus, and the run starts; no question arrives afterwards (R3–R6, R8).
2. A sample directive in a scratch repo yields three worktree builds, a judge's reason, and main holding the kept build, every check passing (R13–R16).
3. A builder killed mid-run is restarted and the run finishes (R9–R11).
4. The finished run shows numbered 780x1688 banner screens, verdict first (R17).
5. `test/run` ends `PASS`; planner, worker and evaluator files are unchanged (R1–R2, R18).

## Facts
Research ran after round 1, because the user asked for it and round-2 options rested on it; tiers external and repo. Headings are in `plans/research/autonomous-workflow.md`.
- Checker, criteria and judge design: "Anthropic: harness roles and what failed", "Picking a winner", "Worker count and cost".
- Headless runs, worktrees, flags: "Claude Code features for parallel isolated runs", "Unattended permissions".
- Report form: "Screens the user approved".
- Guard scope, `settings.json` denies, files to touch: "Repo: what blocks and what can be reused".
- Unverified: whether run-agent's `schedule` accepts an agent name beyond its four (no call made; only `--next` was read); both outcomes built: requirement 10.

## Requirements
Parts from: "a new workflow that's separate … directive with success criteria … makes the entire thing … including checking … multiple workers in parallel … keeping the best one"

A. A new, separate workflow: serves done-check 5
1. (default) New files, written to `docs/agent-style.md`: `agents/director.md`, `orchestrator.md`, `builder.md`, `checker.md`, `judge.md`, and `skills/autopilot/scripts/autopilot.sh` (names assumed).
2. (user, "separate") Planner, worker, evaluator and usage-guard files stay unchanged; run files live in `plans/auto/<run-id>/`.

B. Directive with success criteria: serves done-check 1
3. (user, "New agent, runnable checks") The director asks through menus and writes `DIRECTIVE.md` and `criteria.json`: id, text, check command or screen capture, `passes`.
4. (user) It keeps asking while a criterion needs a person's eyes, and runs every check once, rewriting any that errors.
5. (user, "3, changeable at the start") 3 builders unless the user names 1–5.
6. (default) It refuses a dirty tree, then starts the orchestrator in the same pane through run-agent.

C. Makes the entire thing, unattended: serves done-checks 1 and 3
7. (user, "Agent on top, uses the script") The orchestrator decides; script subcommands make worktrees, launch builders, run checks and merge, each printing one status line.
8. (user, "never contact me") The four run agents lack AskUserQuestion; headless runs use `--permission-mode auto --permission-prompts none`; refused actions and unsettled points go in `ASSUMED.md`.
9. (user) A builder silent for 15 minutes (default) or exited without its done marker is reported stalled; the orchestrator restarts it in its worktree.
10. (user) At the usage limit the script waits for the reset; the orchestrator schedules its relaunch "after window": if run-agent's `schedule` accepts `orchestrator`, as is; else that name is added.
11. (default) A relaunched orchestrator continues from `state.json`, repeating no finished step.
12. (user, "leave it out") No time, round or cost cap.

D. Parallel workers, keep the best: serves done-check 2
13. (user) Each builder is headless `claude -p --agent builder` in its own worktree, branch `auto/<run-id>/b<k>`; criteria and checks live outside the worktrees.
14. (user, "Checks first, then a judge") Failing builds are out; two or more passers go to a fresh judge comparing diffs plus check output pairwise, writing `JUDGE.md`; a single passer is kept.
15. (user, "Merged into main") The kept build merges locally into main; with none passing, each builder gets its checker's findings and another round.

E. Checking: serves done-checks 2 and 4
16. (user) Checks run by each builder, by a fresh checker from a clean checkout, and on main after the merge, where a failure undoes the merge and starts another round.
17. (user) Report through `phone-shot.sh`: 780x1688 pictures bannered "RUN <id> - k of n", 5–8 short lines each, read into the chat: verdict, each criterion's evidence, why kept, Assumed (or "none"), Not done, rounds and hours.

F. Repo fit: serves done-check 5
18. (default) `test/features.txt` gains the feature, with tagged tests using a stand-in `claude`; `README.md`, `agents/README.md`, `agents/USAGE.txt`, `ARCHITECTURE.md` and `CHANGELOG.md` name the workflow.

## Constraints
- Stack as the repo has it: bash 3.2, python3 stdlib, bats through `test/run`.
- `settings.json` is not edited; `bypassPermissions` is never used.
- No agent is named `worker`, `planner` or `evaluator` (denied as subagents; guarded).
- No push, tag or release.

## Acceptance criteria
- [ ] Done 1 / R3–R6: `criteria.json` has a check per criterion; the orchestrator runs in the director's pane.
- [ ] Done 1 / R8, R12: no AskUserQuestion in the run agents, no cap in the script.
- [ ] Done 2 / R7, R13–R16: three run worktrees mid-run; afterwards `JUDGE.md` and the merge on main.
- [ ] Done 3 / R9–R11: kill a builder, then the orchestrator; the run finishes.
- [ ] Done 4 / R17: report PNGs are 780x1688, bannered, verdict first.
- [ ] Done 5 / R1–R2, R18: existing agent files undiffed; `test/run` ends `PASS`.

## Amendments
- 2026-12-05 "The time desn't seem right. It says 0.0 hours"
  - [ ] The report's run time (screen 1 and the Rounds and hours screen) is the real wall-clock length of the run, from `start` to the merge, written in minutes under an hour (e.g. "14 min") and hours and minutes above; never "0.0 hours". (user)
    Replaces: R17 "rounds and hours" wording
- 2026-12-05 "Also, I don't want the long test suites to run. They take way too long and are not necessary for this"
  - [ ] No long test suite (`test/run`, `test/run all`, repeat runs) is run for this work; Done 5 is met by the existing agent files being undiffed.
    Replaces: Done 5 / R18 "`test/run` ends `PASS`"
