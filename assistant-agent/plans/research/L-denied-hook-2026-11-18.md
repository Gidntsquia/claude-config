# Research: the PermissionDenied hook check (2026-11-18, 9:25 PM ET)

CC = `/home/jaxon/files/claude-config`, AA = `/home/jaxon/files/assistant-agent`.

## The check
`CC/install.sh` lines 264–270. Line 264 comment: "the PermissionDenied hook logs denials for one week (denied-until),
then the helper review job removes it". Line 265 reads the date from `~/.claude/run-agent/denied-until`. Line 266 tests
whether any PermissionDenied hook command in `~/.claude/settings.json` contains `--denied`. Line 267 tests whether today
is later than that date. Line 268 fails with `PermissionDenied hook still in settings.json after $until_d (review
$C/run-agent/denied.log, remove the hook and denied-until)`. Line 269 passes before the date; line 270 passes when the
hook is gone. Lines 473–476 schedule the review once through `run-agent.sh --install-denied`.

## The hook
Two copies: `CC/settings.json` line 82 and `~/.claude/settings.json` line 83 (a regular file, not a link). No matcher;
command `~/.claude/skills/run-agent/scripts/run-agent.sh --denied`, timeout 10. The script (`run-agent.sh` lines
262–285) appends a line to `~/.claude/run-agent/denied.log` (ET time, tool, command, reason) for each denial whose
command names run-agent, ignores every other denial and prints nothing.

## History
Added in CC commit 0c73b72 (2026-11-01, "run-agent v1.3.1: narrow allow rules, PermissionDenied log, ..."); later
commits on the same text: e1b043d (2026-11-03), 53a457e (2026-11-15), 238bb09 (2026-11-18). `CC/CHANGELOG.md` line 118:
the hook lives one week, then a helper reviews the log, proposes an allow rule per entry and removes the hook and the
denied-until note (job text at `run-agent.sh` line 305). `CC/plans/eval_r48_checks.log` line 138: job #45 fired on
2026-11-08 at 10:51 PM ET; the hook stayed. `CC/plans/WORKER_NOTES.md` line 45 calls the FAIL "the user's own settings".

## State today
`~/.claude/run-agent/denied-until` reads "denied-until: 2026-11-08". `denied.log` has 49 lines (89 KB), newest entry
2026-11-17 02:08 PM ET. Outside the hook's own code, tests and docs, only the two settings.json files name `--denied`
or `denied.log`.

## install.sh --check today
One FAIL line: "FAIL PermissionDenied hook still in settings.json after 2026-11-08 (review
/home/jaxon/.claude/run-agent/denied.log, remove the hook and denied-until)". Assistant line: "PASS assistant agent
(agent file, MCP server and guard hook in /home/jaxon/files/claude-config/assistant; starts only where a project links
it)". Exit code 1.

## try-server and evalchk
`AA/plans/evalchk/run-212115.txt` ends "try-server: PASS (7 cases + guard-check)", "try exit 0"; the style check exited
0. `AA/plans/evalchk/` also holds folders 1107, 1107b, 1107c, 1118, d-prev, r5 and the files checks-1106.txt,
replay-1106.txt, replay.txt, run.txt, status-view.md, status.md, tests.log, greps.txt, style.txt.

## Ways to make the check pass
(a) Do the planned review, then delete the hook entry and `denied-until`: denials are no longer logged. (b) Move the
date: logging continues, the FAIL returns on that date. (c) Remove the check: logging without end, against the one-week
plan. `CC/settings.json` also carries the hook, so a later install merge would add it back unless it leaves that file
too. The user chose (a).
