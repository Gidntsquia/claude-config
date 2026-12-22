# H: the failed retile and the corrections since Nov 14

Written 2026-11-17 by the planner from the researcher's reply (checked 1:36 PM ET). Transcripts are under
`~/.claude/projects/-home-jaxon-files-assistant-agent/`; read them with `python3 -I`.

## The retile session
Session `cfd6c500-2d71-4841-b54f-d01270c0438f.jsonl`, Nov 17, 1:16 PM ET, after `/clear`. The user typed two messages:
"Retile" (1:16 PM) and "Fix it" (1:22 PM).

1. `assistant_panes` and `assistant_projects`.
2. `assistant_layout(action="retile")` returned `done=true`, `moves=[]`. It closed kelp (`1:1.2`, `%5`,
   run-agent-skill-improver's evaluator), oyster (`%7`, evaluator-building's evaluator) and yarn (`%9`, ai-sandbox's
   helper) and closed window `1:2`. Each close gave the reason "also runs in kelp (1-2:1.2, %5), kept as the newer":
   the "newer duplicate" was the same pane id listed a second time under the grouped tmux session `1-2`. The only copy
   of each agent was reset. `say` read "run-agent-skill-improver's older evaluator is closed; …". No error.
3. Three `assistant_launch(resume=True)` calls to bring them back. Two opened new sessions 2 and 3 (`%20`, `%25`)
   with the note "win.sh did not find it ... not placed". The third (ai-sandbox's helper) took `%20`, "took the pane
   of run-agent-skill-improver's finished evaluator", displacing the evaluator reopened a moment before.
4. A fourth launch put that evaluator in `0:1.4` (`%2`), "took the pane of planner-building's finished evaluator".
5. The reply was a long apology with bold and bullets (the file allows 30 words, no bold, no bullets).
6. After "Fix it": Bash grep and sed on `mcp/server.py`, a patch through a Python heredoc, its own test script.
7. `assistant_layout(move)` of `%25` and `%20` with `force, confirmed`: both returned `done=false` ("no quarter named
   'melon' in window 1 (names there: ); the pane is in as yuzu") although the panes had moved.
8. Raw `tmux list-panes` and `capture-pane` through Bash, then windows `2:1` and `3:1` closed.

End state: `0:1` = pet, assistant, guardrail-builder shell, run-agent-skill-improver evaluator; `1:1` = pet, shell,
ai-sandbox, evaluator-building. Planner-building's evaluator was not reopened; the cat and squid windows are gone.

## Corrections since Nov 14
- f41e553b, Nov 15 5:16 PM, wrong target: "Make sure the worker for guardrail is the non-worker agent that I
  discussed in the planner session" (it had booked the standard worker).
- f41e553b, 5:18 PM, outside its tools: "The run agent planner seems done. Investigate why your watcher hasnt
  triggered yet" (a Bash watch matching the wrong closing line).
- f41e553b, 5:20 PM: "The guardrail bulder planner just finished-- the watcher didn't succeed again".
- f41e553b, 5:23 PM, wrong target: "Make sure the run-agents sessions are scheduled for after the window".
- f41e553b, 5:26 PM, wrong target: "It should start with a fresh session so that we don't have an invalid cache"
  (it had booked a resume).
- bad80975, Nov 14 11:18 PM, outside its tools: "Remove that; I simply want you to schedele run-agent runs for ones
  that don't have it scheduled already for after this window and the window after that, too" (it had written its own
  `limit-watch.sh` daemon).
- 79f3b9ec, Nov 14 10:29 PM: after "Start things up for me" the user interrupted the third of three evaluator launches.
- No complaint typed, misread pane state: 2ed249f5 and 8d586cb7 (Nov 15) typed `tmux send-keys` into shells because
  the launcher did not recognise the prompt character; 69a6f894 (Nov 15 2:37 PM), on "close all the random
  evaluators", force-closed three evaluators that were waiting on questions.
- Overnight (`plans/CLAUDE_PROJECT_GUIDE.md` lines 33–44): a scratchpad `watch.sh` restarted five or more times; an
  evaluator's "Ready for me to move windows and start?" answered yes while the user slept; two stray sessions opened
  by launches; a close reported as "plans's worker is closed" because the pane's cwd was the `plans` folder.

## Root causes (12)
- Tool did the wrong thing, 4: retile closed grouped-session copies as duplicates; launch rejected shells whose
  prompt ends in the nerd-font glyph (three sessions); launch opened new sessions that were not placed on screen; a
  move happened and reported `done=false`.
- Tool result misleading, 2: retile's "older ... is closed" with `done=true`; launch's "took the pane of finished X".
- Agent ignored its file, 4: raw tmux, editing its own server, long bold replies, watch scripts.
- Rule missing, 2: nothing says stop after a destructive mistake; nothing covers schedule details (fresh or resume,
  which agent).

## What in the secretary file fed the mistakes
- "take a second route in the same turn" (lines 69–71): the three chained resumes, the raw `tmux send-keys`.
- "the details are yours" plus held projects: the self-made watchers and the question answered overnight.
- "close the ones in `older_panes` when you next act": trusted retile's wrong closes.

## Server, as read
- Retile: `mcp/server.py` 3160–3215; duplicates 2925–2946 and `_duplicate_groups` (2396) group agent panes by
  `realpath(cwd)`. Order: close every older idle duplicate without asking, restart pets, moves per session, close
  empty pet windows, fill quarters, return `done=true`. No rollback; closes come before moves.
- Uncommitted diff (written by the assistant in cfd6c500): `_pane_rows` keeps each pane id once; `PROMPT_END` gains
  the nerd-font prompt glyph.
- Pane states (425–552): pet, idle-bash, running, trust, waiting, error, done, idle, other. Not told apart: a
  usage limit from other errors beyond a regex; a planner's design question from a permission prompt when the menu
  has no kind; a turn ended on a background shell from idle; an answered menu not yet redrawn. The launcher's
  free-shell test (line 1548) reads the prompt character on screen, not the `idle-bash` state.
- Stage rules (899–977): no rule for `## Stopped at usage limit` or `## Waiting` in `plans/WORKER_NOTES.md`, so such
  a worker reads as "finished, evaluator next".
- Hook: `scripts/hooks/guard.py` is matched only for `assistant_send` and `assistant_layout` (frontmatter line 17).

## Style check and desktop check
`tests/agent-style-check.sh`: body 140 lines at most; description 20 words at most; known frontmatter keys, model
`claude-opus-5-5`, effort medium; no "never" outside code spans; no all-caps word of 3+ letters outside its
allow-list; no `**`, emoji, em or en dash; no repeated sentence of 6+ words; three to five `<example>` blocks of 8
lines or fewer; no line with two or more semicolons unless it starts with `-` or `→`. Numbered steps and tables pass.
`plans/DESKTOP_CHECK.md` holds 12 orders; no verdict on any was ever recorded.

## Earlier answers the Nov 14 plan set aside
A-18 statement of intent; B-1, B-15, B-i1, E-2 read-back; B-4 "narrow the job when unsure"; B-2/A-11 ask before
hard-to-undo steps; B-19, B-20 proposals; B-i6 undo ledger; B-i10 name the next failure (`G-secretary-map.md`).
