# restore-sessions: its history, what the notes record, and the false failure of its check

Answers: when restore-sessions was built and changed; what the worker recorded of its four real e2e runs; whether the check's false failure has a confirmed cause; what the user asked for in October; which earlier requirements were met only on stand-ins; which practices from pane-tool research apply.

Researched 2026-12-20, 1:24 PM ET, from `plans/` notes, `git log -- skills/restore-sessions` and this project's transcripts.

## The worker's four real e2e runs (2026-12-20 ET)

- 12:06 AM: 12 of 12. About 12:31 AM: 11 of 12, "alpha's input box showed `/run-agent evaluator "."`, which no script typed (5 send-keys, none with it)". Third run: 11 of 12 with `RS_NO_WT=1` (no Windows window opens, so that check cannot pass). About 12:35 AM, final code: 12 of 12.
- Restored each time: four real Claude sessions (alpha, beta, gamma, delta) and two Windows Terminal windows.
- The failing check's output was not kept word for word. The worker's view: "probably Claude's own grey suggestion, not confirmed, did not come back".
- Source: `plans/WORKER_NOTES.md` "For the evaluator", last bullet; `plans/cleanup/9/explained.txt` names only the two passing runs.

## The false failure: where it comes from, and the evidence

- Two places make the check: `is_resumed` in `skills/restore-sessions/evals/e2e.sh:220-236` needs the screen to match `grep -qx '❯ *'`; `check_prompt` in `skills/restore-sessions/scripts/resumed_pane.py:89-90` adds `input box is not empty: <line>` when anything follows `❯`. Neither tells grey suggestion text from typed text.
- The cause is not confirmed. The failing run's pane text was overwritten by the 12:35 AM run (`~/.cache/claude-config-cleanup/e2e/out/`), and the captures are `capture-pane -p` text, which drops colour.
- Indirect evidence: the user's own run reports in `~/.cache/restore-sessions/<YYYYMMDD-HHMMSS>/report.md` (27 folders, 2026-10-15 to 2026-12-20 12:59 PM ET) hold 9 "input box is not empty" failures with text such as `❯ Continue`, `Continue work on this`, `Cont`, `Cp`, `/`, `Press up to edit queued messages`, `1. Resume from summary (instant, recommended)` (runs 20261015-184911-brawl, 20261028-003630, 20261029-171330, 20261101-215916, 20261103-025439, 20261206-233857, 20261209-085232, 20261212-203042).
- Two more failures look like an agent-label mismatch ("expected worker: pogo-gbl-team-generator, shows worker"). One report has 8 FAIL lines (20261024-002738).

## Other open items in the notes

- `plans/WORKER_NOTES.md` "For the evaluator": `apply.sh` now exits 1 after warnings; `plan.sh` and `find-sessions.sh` print argparse's help; panes.tsv, procs.txt, fixes.txt, check.tsv and after.tsv are no longer written. Behaviour changes, not faults.
- `plans/code-read.md` "Part 9", two findings marked "stands": `apply.sh:213` `RS_WT_PROFILE`, and `plan.py:53` looking for unknown arguments by hand.
- `ARCHITECTURE.md` "Next" (per a Dec 19 session summary): a correction to a missing pane was dropped silently; 751e4c3 now refuses it with exit 3.

## History

- 1b17337, 2026-10-15 7:08 AM ET: first build, "user-only skill that reopens the Claude sessions a WSL/Windows stop killed".
- 2026-10-15: 86a8b9b (sessions open at the stop, 60-min window, no preview box), a5b96e4 (skips sessions closed with /exit), d622a3b (Ubuntu WT profile).
- 2026-10-24: cd4dd0f (creates every window of a new tmux session), 69fc785 (restored windows no longer stay on top), 7017e49 ("one session per project, keep models, show every window"; a model mismatch is a FAIL, label read from `--name`).
- 2026-10-26 36b2e06 (no personal paths); 2026-11-28 20db16d (apply.sh under bash 3.2); 2026-12-18 test-speed commits; 2026-12-19 8e627fc (verify.sh under bash 3.2).
- Cleanup part 9, PR #32, merge dc0e9ea, installed 2026-12-20 12:25 AM ET: find-sessions, plan and verify became Python modules behind the `.sh` wrappers (e65e23a); apply.sh one function a step (cdcca74); a window nobody watches opens in its own tmux session (4e100a6); a pane that could not be made leaves the others (d5d21f7); apply.sh exits 1 when a step failed (07d59c0); 44c6ef0 (an earlier session is listed under the folder it was started in); 1f4a6bd (model id without a minor version); 99bf5c2 (nothing typed into a session that appeared since the plan); 493e0b2 (a WT window that did not open is a WARNING).
- The one plan and eval about the skill: `plans/archive/PLAN-2026-10-15-restore-sessions.md`, `plans/archive/EVAL-2026-10-15-restore-sessions.md` (verdict ship; the user said "Works"). The Oct 24 rebuild had no plan.

## What the user asked for in October (word for word)

- "Make a user-only skill (the model must never invoke it on its own; only I can run it with a slash command) called /restore-sessions. It brings back my Claude Code sessions and tmux layout after WSL or Windows stops them, for example after a Windows Update restart or a WSL update, and puts a terminal pet in the top-left pane of every tmux window."
- Answers: "Ask me, prefilled with a guess"; "SKILL.md + find-sessions.sh"; "Plan table, then yes/no"; "Fixture picks exactly the 3, and live panes sit at the right prompt"; "Within 10 minutes"; "Random, no repeats"; "New tmux window in the same session"; "Bring it to front with win.sh".

## Met only on stand-ins

- Every pass of the October eval was on the private `rs-e2e` tmux server with copied transcripts, not a real stop. Since the Oct 24 rebuild every test runs on stand-ins; only `evals/e2e.sh` ran real Claude, 4 times.
- "live panes sit at the right prompt" is the check that fails in real use. "Within 10 minutes" became 60 minutes (86a8b9b) without a plan.

## This project's transcripts hold no real use

- 89 transcripts, the oldest from 2026-11-20; none has a typed `/restore-sessions`. Seven run the skill's scripts as build or test work.

## Practices from earlier pane-tool research that apply

From `plans/research/code-cleanup-locks-and-reminder.md`, `assistant-agent/plans/research/H-last-session-2026-11-17.md` and `C-transcript-audit.md`:

1. The session's folder is the `cwd` whose encoded path matches the transcript's folder name.
2. A grouped tmux session lists the same pane twice; drop repeated pane ids before calling anything a duplicate.
3. Check results against a fresh `tmux list-panes`, never a tool's own flag.
4. A menu or "(Recommended)" line is a session waiting, not idle.
5. End on the final state in one plain sentence, with no offers and no `claude --resume` commands handed to the user.
6. The user's words elsewhere: "reopen" means `claude --resume` of the old session; "I want things to be 2x2" (Nov 5); no window holding only a pet.
