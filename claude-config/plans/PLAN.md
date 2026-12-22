# Spec: the usage guard lets the user OK what he wants, stops reads and no-claude commands from counting as tampering or launches, and makes workers plan launches up front

## Ask

First message: "I want to improve the usage guard. Firstly, I want to lift it temporarily so that we can make edits to it during this round. Then, I want the following:
- Audit how successful the guard has been at reducing agent misalignment with respect to token efficiency over the last month
- From what I've seen, the usage guard has blocked a lot of good changes and there isn't any path to OK them even with my explicit permission. Investigate.
- Also, the workers who end up running into the usage guard tend to simply schedule there runs for the next day instead of finding a more efficient pathway to do what they want, or better yet finding a more efficient pathway before hitting the usage guard limits."

- How you OK a blocked action: "Both" (a prompt in the worker's pane and a command in your own terminal)
- At the cap with no cheaper check left: "Option 4. However, I want to avoid getting into this situation in the first place" (Option 4 = "Book a run after midnight")
- The audit: "Research file is enough"
- How you would tell it is right: "Next month's audit"
- What keeps a worker off the cap: "Plan, then guard holds it (Recommended), Warn at 80% and 95%, Cheaper model for checks, Option 4 is not related to the usage guard. It's expected and proper that the worker uses most of the tokens. Focus just on the usage guard guardrail for this plan"
- How long an OK lasts: "I set the goals, you decide details"
- With nobody at the pane: "See previous. And back up your answer with sufficient research"
- What to keep for next month's audit: "See previous"
- Standing instructions: options must come from what others have done ("Add online research— I want to see what top other people have done and then do something similar. These are solution guesses, which I don't like"); details are the planner's, backed by research.

Open: none.

## What to build

"I want to improve the usage guard. Firstly, I want to lift it temporarily so that we can make edits to it during this round. Then, I want the following: …" (quoted in full under Ask): lift the guard for this round, keep the month's audit and a baseline for the next one, give the user a way to OK what the guard blocks, and make workers fit their launches to the day before they reach the cap, focusing "just on the usage guard guardrail for this plan".

## Done when

1. This round's worker edits `hooks/usage-guard/` and `agents/worker.md` with no usage-guard block while other workers stay guarded, and afterwards the guard is linked again and `./install.sh --check` passes (A1–A3).
2. This month's 48 blocked commands, replayed through the new guard, give: reads, notes and commands that start no claude pass; real edits of guarded files ask; real launches past a limit still stop (C1–C4, D5).
3. In a worker pane the user is at, an edit of a guarded file shows a Yes/No prompt that applies that one edit; in a scheduled worker it is refused with the exact `guard allow` line, and the worker carries on (C5–C8).
4. A worker that launches claude writes a launch plan before its first launch, is warned at 24 and 29, cannot exceed its plan without the user, and at 30/30 books a worker for 12:05 AM instead of waiting or ending not done (D1–D7).
5. In January, each December/January day a worker ran has a saved totals file, and transcripts older than 30 days are still there (B1–B2).

## Facts

Research ran before round 1 (the repo, the guard log and an EVAL existed, and the ask named an audit), after round 2 (the user asked what others have done online) and after round 3 (gaps the answers left); tiers `repo` and `external`, 12 researchers, 2026-12-20 3:50–4:36 PM ET.

- Of 48 blocks Nov 20–Dec 20, about 40 hit reads, notes or commands that start no claude; every day over 30 launches ran under a user unlock; worker main sessions, not launches, spend most tokens: `plans/research/usage-guard-month-audit.md`, "Counts" and "Which blocks stopped real waste".
- 29 of 34 guard-state blocks came from the text rule (usage_guard.py:42, :322, :327); the 5 path blocks were all wanted; `guard allow` never lifts that rule: `plans/research/usage-guard-blocked-changes.md`, "R6" and "Paths that exist today".
- No worker booked a run after a guard block; at the cap they ended not done (4) or slept to midnight (1); worker.md:105, :111-112 and :145-150 steer them: `plans/research/usage-guard-worker-deferrals.md`, "Cases" and "worker.md today"; `plans/research/usage-guard-after-midnight.md`.
- Every tool checked (Claude Code, Codex, Cursor, Gemini) guards its config by the resolved path of a write and never blocks reads: `plans/research/usage-guard-others-protection.md`, "What counts as tampering".
- Agent tools approve one action by a keypress; PIM, AWS TEAM and Teleport grant a logged time box with a reason; unattended runs turn the ask into a deny: `plans/research/usage-guard-others-approval.md`, "Findings".
- Probed: a hook `ask` draws Claude Code's Yes/No prompt in an auto-mode `--agent` session, never times out, can be answered through Remote Control, and `--settings '{"permissions":{"denyInsteadOfPrompting":true}}'` turns it into a deny with the hook's reason shown: `plans/research/usage-guard-ask-probe.md`.
- Ramp Labs: an in-prompt budget counter changed nothing and agents approved 97% of their own budget raises; OpenAI's Cookbook controller reserves cost before each call and refuses past the budget; OpenHands/Docker warn near the cap: `plans/research/usage-guard-others-budgets.md`, "Studies and designs".
- Judges (judge-loop, capy_panel) and report-writer require Opus; the 14 opus launches a worker chose itself were fresh-reader `claude -p` runs; a plan file under `~/.cache/claude-guard/` is out of the worker's reach: `plans/research/usage-guard-models-and-plan.md`.
- `cleanupPeriodDays` defaults to 30 and is unset here, which is why transcripts before Nov 30 are gone: `plans/research/usage-guard-measuring.md`, "Claude Code's own records".
- Lift steps and the risk of editing the live guard (a syntax error under `onFailure: block` blocks every session): `plans/research/usage-guard-lift.md`, "Options for this round" (steps not tried).

## Requirements

Parts from the first message: "lift it temporarily … Audit … blocked a lot of good changes … there isn't any path to OK them … finding a more efficient pathway before hitting the usage guard limits".

A. Lift for this round: serves done-check 1
1. (default, research pick) Before the worker starts, the user runs `rm ~/.claude/hooks/usage-guard && cp -r ~/files/claude-config/hooks/usage-guard ~/.claude/hooks/usage-guard`, then starts the worker with `claude --agent worker --settings '{"disableAllHooks": true}' "."`. Other sessions keep today's guard from the frozen copy.
2. (default) The worker edits only the clone; its final message ends with the restore line `rm -rf ~/.claude/hooks/usage-guard && ln -s ~/files/claude-config/hooks/usage-guard ~/.claude/hooks/usage-guard && ./install.sh --check`.
3. (default) The worker deletes the stale untracked `hooks/usage-guard/test.sh.bak`.

B. Audit and next month's baseline: serves done-check 5
1. (user, "Research file is enough") The audit is `plans/research/usage-guard-month-audit.md`; nothing is built to produce it.
2. (default, research pick) The repo's `settings.json` gets `"cleanupPeriodDays": 3650`, and the worker's final message tells the user to add the same line to `~/.claude/settings.json`. On the first SessionStart of a day, the hook starts `guard usage <yesterday> <project>` detached for every project with a `<yesterday>.count` and no `<yesterday>.usage.json`.

C. A path to OK what the guard blocks: serves done-checks 2 and 3
1. (default, research: all tools are path-based) The guard-state rule blocks only writes whose resolved target is a guarded path (Edit/Write/NotebookEdit/MultiEdit targets, `>`/`>>`/`tee`/`cp`/`mv`/`rm`/`sed -i` targets) and `guard allow|revoke|recount|plan`. Reads, `git add`/`git diff`, and text naming guard files pass.
2. (default) A script the worker runs is checked for writes to guarded paths, not for guard words.
3. (default) A WORKER_NOTES.md append that quotes a block line passes.
4. (default) `tmux send-keys` or `paste-buffer` aimed at the worker's own pane (`$TMUX_PANE`, no `-L`/`-S`) is blocked, so nothing it starts can answer its own prompt.
5. (user, "Both"; default scope: once) A guarded-file write, a launch past the daily cap or past the launch plan, and a direct opus/fable launch (D4) return `permissionDecision: "ask"` with a reason naming the action; Yes applies that one call and logs `OK`; No blocks it.
6. (user, "Both"; default scope: time box, as PIM/TEAM/Teleport) `guard allow <edits|cap|plan|model> <minutes up to 120> "<reason>"`, from the user's own terminal, lifts that one rule for the project; the reason and expiry go in the log. `guard allow 2h` without a rule keeps today's meaning. Run outside a git repo, it refuses and names the project folders seen today.
7. (default, research: Gemini, `-p`, denyInsteadOfPrompting) run-agent's scheduled path (`runner.sh` `wrap_recorded`) starts workers with `--settings '{"permissions":{"denyInsteadOfPrompting":true}}'` and `RUN_AGENT_SCHEDULED=1`; there the ask reason ends with the exact `guard allow …` line.
8. (default) worker.md: on such a refusal the worker writes the blocked action and that line under `## Waiting on you` in WORKER_NOTES.md and carries on with other work.

D. A cheaper path before the cap: serves done-checks 2 and 4
1. (user, "Plan, then guard holds it") Before its first launch the worker appends `## Launch plan — <time> ET` to WORKER_NOTES.md: one line per criterion with its launches, then `Total: N`.
2. (default) On the session's first launch the hook reads `Total`, stores it in `~/.cache/claude-guard/<project>/plan/<session_id>.json` and ignores later edits. No section, or N above what is left today: blocked, saying which.
3. (user, "Warn at 80% and 95%") Warnings at 24 and 29 replace 20 and 25: "usage-guard: 24/30 used, 6 left today; plan used 9 of 12".
4. (user, "Cheaper model for checks"; assumed: launches the worker writes itself) A direct `claude -p` with `--model opus|fable|claude-opus-*|claude-fable-*` asks (C5), naming the same command with `--model sonnet`; `--agent report-writer` and launches inside scripts (judge-loop, capy_panel, e2e.sh) keep their model.
5. (default, research: false counts) Count 0, no flag check: `judge-loop.py page|status`, `run-agent.sh --list|--parse|--next`, `bash -n <script>`. An interactive `claude --agent <name>` with no `-p` counts 1 and needs no budget flags (they work in print mode only).
6. (user, "Option 4") At 0 left with no claude-free check and nothing else buildable, the worker writes `## Waiting — <time> ET` and calls `mcp__run-agent__run` (agent `worker`, this session's prompt, `at = "12:05am"`, its model and effort).
7. (default) worker.md: :105 forbids scheduling only the blocked command; :111-112 "carry on" becomes "carry on while launches are left"; :145 includes the daily cap; :19 names `## Waiting`.

also, built after the above: README, ARCHITECTURE.md and CHANGELOG.md `## Unreleased` lines for each rule change.

## Constraints

- Python 3 stdlib for the hook, bash for scripts, as today. Tests extend `hooks/usage-guard/test.sh` cases and `replay_bash.py`; `test/run` ends `PASS <n> tests`; `test/ceiling.txt` unchanged.
- No real `claude` in tests (the fake on PATH), except the one pane-prompt check in criteria.
- `~/.claude/settings.json` is the user's; the worker edits only the repo's `settings.json`.

## Acceptance criteria

- [ ] Done 1 / A1–A3: the worker's session log shows edits of `hooks/usage-guard/usage_guard.py` and `agents/worker.md` with no `blocked by usage-guard`; after the restore line, `./install.sh --check` prints PASS for the guard link.
- [ ] Done 2 / C1–C4, D5: `replay_bash.py` over the log's 48 BLOCK commands of Nov 20–Dec 20 prints, per command, pass/ask/block; every read, note, `judge-loop.py page|status` and `run-agent.sh --list` passes; the 5 guarded-file writes ask.
- [ ] Done 3 / C5–C8: in a scratch HOME tmux pane, a worker's Edit of a guarded settings file shows "Do you want to proceed? 1. Yes 2. No"; Yes applies it and the log has `OK`; the same with `RUN_AGENT_SCHEDULED=1` and denyInsteadOfPrompting is refused with the `guard allow edits` line, which WORKER_NOTES.md holds.
- [ ] Done 4 / D1–D7: test.sh cases show a launch with no plan blocked, launch 25 of a 24 plan asking, warnings at 24 and 29, an opus `-p` asking with the sonnet command named, and worker.md's cap rule booking `at = "12:05am"`.
- [ ] Done 5 / B1–B2: the repo's `settings.json` has `cleanupPeriodDays: 3650`; a test.sh case with yesterday's count file and no usage file starts `guard usage` once.

## Amendments
- 2026-12-21 "Option 1, fable low worker" (option 1 was: "I write down the missed days and the uncounted launches and start the worker on them.")
  - [ ] Every past day that has a launch count and no saved totals gets its totals file when a worker next starts, not only yesterday. Observe: in a scratch home with counts for yesterday and for three days ago, one worker start leaves a totals file for both.
    Replaces: B2's "yesterday" only.
  - [ ] A launch the user approves with Yes counts toward the day's 30 and toward the launch plan. Observe: with the count at 11, an approved launch leaves it at 12 and the plan's used number goes up by 1; an answer of No leaves both unchanged.
