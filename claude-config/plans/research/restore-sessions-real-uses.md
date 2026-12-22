# restore-sessions in real use: the 11 runs the user typed, Dec 6-20 2026, and what he corrected

Answers: what annoyed the user about restore-sessions; which sessions it left out and by which rule; his word-for-word corrections; false FAILs of its check; 5-pane windows; the assistant session's own pane; how long a restore takes.

Researched 2026-12-20, 1:25 PM ET, from transcripts under `~/.claude/projects/` outside claude-config. Times are ET. Transcripts older than about 30 days are gone, so uses from Oct 15 to mid-November are not on disk.

## Where the uses are

- 11 real uses (the user typed `/restore-sessions`): 10 in `-home-jaxon-files-assistant-agent` (typed inside a `claude --agent assistant` session), 1 in `-home-jaxon-files`. The claude-config project holds none.
- No restore was started by the assistant on its own.

## Each use

| Session | When | Typed with | Reopened | Check | Took | What went wrong |
|---|---|---|---|---|---|---|
| c52770e3 | Dec 6 11:38 PM | nothing | 3 | 1 FAIL `'❯ Continue'`, false: the user had queued "Continue" | 1 min | false FAIL |
| df53f321 | Dec 8 4:21 PM | nothing | 2 | PASS | 2.5 min | "Login expired" first; a worker in a `plans/` folder skipped as "test/temporary folder" |
| ee5e9107 | Dec 8 11:52 PM | "except for the assistant session (i only want 1 assistant session)" | 1, then 1 more | PASS | 6.5 min | the claude-config session (cwd `~/files/claude-config/plans`) skipped as temporary; a planner he asked for did not exist |
| f394db72 | Dec 9 8:51 AM | same words | 2 after `--fix "keep 0fb9ad9b"` | 2 false FAILs `'❯ /'`, `'❯ Press up to edit queued messages'`: he was typing during the 12 s check | 3 min | "Login expired" first; the claude-config worker left out of the plan |
| 6444e362 | Dec 11 9:01 AM | nothing | 7 | 1 FAIL, true: he had handed that pane to a new worker | 4 min | window 1:2 held 3 panes; he typed "Retile"; a resumed session exited during the retile |
| 07add08c | Dec 12 8:30 PM | nothing | 3 | 1 FAIL `'❯ 1. Resume from summary (instant, recommended)'; agent … shows (none); mode: expected auto, shows default`: Claude Code's resume-from-summary menu read as a broken session | 1.7 min | false FAIL |
| 60491098 | Dec 13 10:57 PM | nothing | 2 | 2 FAILs "no Claude prompt (pane runs bash)"; both panes ended up running fresh workers (cause unverified) | 2.5 min, follow-ups to 11:12 PM | `--fix "keep 55fd39c3"` refused "no such session in the plan" (last written Dec 8); the assistant's own launch then picked an empty launcher session and put a window off-screen |
| 5a44ac7e | Dec 14 11:28 PM | nothing | 3 | PASS | 1.2 min | a mod worker and a mod evaluator skipped as "older session in … (newest there: …)"; the assistant did not close itself when asked |
| e8ff22b4 | Dec 17 4:24 PM | nothing | 3 | PASS | under 1 min | window 0:1 ended with 5 panes, the assistant's own pane the fifth |
| ed789e90 | Dec 19 11:44 PM | "and remove this session" | 3 | PASS | 2 min | 5 panes again; the assistant asked about a dead timer; the self-close came back interrupted |
| 8ad9fc9d | Dec 20 12:59 PM | nothing | 3 | PASS | 1.5 min | 5 panes again; the claude-config worker with unfinished work (2a09276c) and a mod worker skipped as "older session" |

## The user's words (all in -home-jaxon-files-assistant-agent)

- ee5e9107, Dec 8 11:53 PM: "Also reopen street brawl mod planner"; 11:54 PM: "Just open a planner session in that repo"; 11:58 PM: "One session is missing. My claude config one".
- f394db72, Dec 9 8:53 AM: "There should be a claude config worker as well".
- 60491098, Dec 13 10:58 PM: "Also worker session in deadlock street brawl helper"; 10:59 PM: "Open the brawl helper worker too"; 11:05 PM: "I want deadlock street  brawl mod opened regardless"; 11:08 PM: "The tmux 1 window doesn't open properly"; 11:11 PM: "I can't open it. Clicking the tab does nothing" (the window sat at y=1399 on a 1440-px screen; the assistant's launch tool placed it, not apply.sh).
- 5a44ac7e, Dec 14 11:29 PM: "Yes, and close this assistant session"; 11:32 PM: "I want this assistant agent replaced with the claude config repo".
- 6444e362, Dec 11 9:06 AM: "Retile".

## Faults, ranked by how often and how strongly he reacted

1. Sessions he wanted were left out, 4 uses, the strongest reaction. Three rules do it: the folder rule `TEMPORARY_FOLDER = re.compile(r"plans|experiments|evals?|eval_.*")` (`skills/restore-sessions/scripts/choose_sessions.py:13`), which hides any session started in a `plans/` folder; one session per repo (`choose_sessions.py:100`); and refusing a named session that was not open at the stop.
2. The assistant session he types the restore in, 4 uses: he wants it left out, closed afterwards, or its quarter given to a project.
3. False FAILs from the check, 4 uses, no complaint: queued or half-typed text and the resume-from-summary menu.
4. Layout: 5-pane windows on Dec 17, 19 and 20, a 3-pane window on Dec 11, one off-screen window.
5. The yes/no question, asked in all 11.

Also: in 6 of 11 uses he ran `/compact` and typed "Continue" by hand in the reopened sessions; "Login expired" opened 2 uses; no duplicates, no closed sessions resumed, no permission prompts.

## What he asks for that the skill does not do

- Leave out the assistant session and end the restoring assistant afterwards.
- Put a project into the quarter the assistant held.
- Reopen any session he names, even one closed before the stop.
- Start a fresh agent when there is nothing to resume ("Just open a planner session in that repo").
- More than one agent per project (the mod planner and the mod worker).

## Not changed by the Dec 18-20 commits

- The `plans/` folder rule, the one-per-repo rule, the input-box check and closing the assistant's own pane are as they were (`git log --since=2026-12-06 -- skills/restore-sessions`).

## Unverified

- Why the two Dec 13 planner panes ended up running fresh workers: the transcripts 22018d7f and 4a13011b in `-home-jaxon-files-terminal-pet` and `~/.cache/restore-sessions/20261213-225757/actions.log` were not read.
- Whether 7a1ac4e5 (Dec 20, mode "?") was the right claude-config session over 2a09276c.
