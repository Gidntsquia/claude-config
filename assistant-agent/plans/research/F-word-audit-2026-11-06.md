# F. Word-count audit, before and after the concise rewrite (2026-11-06/07)

Script: `scripts/word_audit.py` (plan R9). Commands, run 2026-11-07 about 2:00 AM ET:

```
python3 -I scripts/word_audit.py logs "$HOME/.claude/projects/-home-jaxon-files-assistant-agent" 2026-11-04T05:00:00Z 2026-11-07T05:00:00Z
python3 -I scripts/word_audit.py replay plans/research/replay-before
python3 -I scripts/word_audit.py replay plans/research/replay-after
```

- Before, logs: every assistant reply in this project's session logs from Nov 4 12:00 AM ET to Nov 7 12:00 AM ET,
  read in place. The logs hold live sessions (the user at the desktop or phone) and the `claude -p --agent assistant`
  replay runs made from this folder; `all` is both.
- Before, replay-before: the agent file as of commit 7a5a06c (before this rewrite) on the same replay scenes,
  saved in `plans/research/replay-before`.
- After: the rewritten agent on the 39 replay scenes, the 39/39 run of 2026-11-07 1:53 AM ET, saved in
  `plans/research/replay-after` (copy of `tests/agent-replay/out`).
- Words: total words of the reply. Prose words: words outside table rows, `→` / `answered` read-back lines and code
  fences. Status replies must carry the full pane table (R5), so their total grows with the pane count of the fixture;
  prose words is the measure the half-target is judged on for every type.
- Reading line: the first paragraph of an act or ack reply says how the order was read ("I'm reading", "I read X as",
  "I'm treating", "can only mean", "so I'm going ahead", …; `READING` in the script). Fact twice: a pane id, clock time
  or quoted text said twice outside a table. Prose+bullets: a fact in a sentence and again in a bullet. Promise: "I'll
  check/look/report …", "next turn", "until you take it back", "from now on I" outside the one proposal's default
  (`PROMISE`). Bold: replies with `**`. Counts in these columns are replies.

## One table

| set | type | replies | mean words | mean prose words | median prose | reading line | fact twice | prose+bullets | promise | bold |
|---|---|---|---|---|---|---|---|---|---|---|
| before, logs all | act | 391 | 124 | 111 | 105 | 31 | 139 | 48 | 17 | 111 |
| before, logs all | status | 137 | 398 | 79 | 68 | 0 | 8 | 5 | 2 | 19 |
| before, logs all | digest | 29 | 267 | 241 | 259 | 0 | 18 | 11 | 13 | 10 |
| before, logs all | repair | 19 | 126 | 114 | 126 | 0 | 12 | 0 | 3 | 0 |
| before, logs all | ack | 23 | 39 | 33 | 24 | 0 | 0 | 0 | 12 | 1 |
| before, logs all | other | 43 | 95 | 95 | 81 | 0 | 1 | 1 | 0 | 13 |
| before, logs live only | act | 36 | 184 | 111 | 96 | 3 | 10 | 5 | 2 | 10 |
| before, logs live only | status | 8 | 364 | 60 | 50 | 0 | 1 | 1 | 1 | 5 |
| before, logs live only | digest | 1 | 315 | 315 | 315 | 0 | 0 | 0 | 0 | 1 |
| before, logs live only | ack | 1 | 284 | 141 | 141 | 0 | 0 | 0 | 0 | 1 |
| before, replay-before | act | 26 | 136 | 133 | 130 | 5 | 11 | 4 | 2 | 6 |
| before, replay-before | status | 7 | 425 | 85 | 77 | 0 | 1 | 0 | 0 | 0 |
| before, replay-before | digest | 1 | 356 | 186 | 186 | 0 | 1 | 0 | 0 | 0 |
| before, replay-before | repair | 1 | 137 | 127 | 127 | 0 | 0 | 0 | 0 | 0 |
| before, replay-before | ack | 1 | 37 | 37 | 37 | 0 | 0 | 0 | 1 | 0 |
| before, replay-before | other | 3 | 108 | 108 | 90 | 0 | 0 | 0 | 0 | 1 |
| after | act | 29 | 46 | 44 | 46 | 0 | 0 | 0 | 0 | 0 |
| after | status | 9 | 372 | 37 | 38 | 0 | 0 | 0 | 0 | 0 |
| after | digest | 2 | 90 | 79 | 79 | 0 | 0 | 0 | 0 | 0 |
| after | repair | 1 | 46 | 34 | 34 | 0 | 0 | 0 | 0 | 0 |
| after | ack | 2 | 6 | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| after | other | 3 | 62 | 62 | 54 | 0 | 0 | 0 | 0 | 0 |

## After against the half-target (mean prose words)

| type | before, logs all | after | after / before | before, replay-before | after / replay-before | half met |
|---|---|---|---|---|---|---|
| act | 111 | 44 | 0.40 | 133 | 0.33 | yes |
| status | 79 | 37 | 0.47 | 85 | 0.44 | yes |
| digest | 241 | 79 | 0.33 | 186 | 0.42 | yes |
| repair | 114 | 34 | 0.30 | 127 | 0.27 | yes |
| ack | 33 | 6 | 0.18 | 37 | 0.16 | yes |

Total words per reply meet the half-target for act (124 → 46), digest (267 → 90), repair (126 → 46) and ack
(39 → 6). Status total words do not (398 → 372, 0.93): the table of every pane is required by R5 and is most of the
reply; the prose around it fell from 79 to 37 words. Against the live-only status replies (8 replies, 60 prose words)
the after value is 0.62, not half; those live replies came from a session with fewer panes and shorter last lines.

Every after reply has zero reading lines, repeated facts, prose+bullet restatements, promises and bold, against 31,
139, 48, 17 and 111 act replies before.

## After the eval fixes (2026-11-07, 10:09 AM ET run)

The agent file after the EVAL.md fixes (status proposal one period, "show me" with no bullets or bold, resume names the
session id only, restart reply leaves out the old session's last words), its 39/39 run saved in
`plans/research/replay-after-1107`; `python3 -I scripts/word_audit.py replay plans/research/replay-after-1107`:

| set | type | replies | mean words | mean prose words | median prose | reading line | fact twice | prose+bullets | promise | bold |
|---|---|---|---|---|---|---|---|---|---|---|
| after, eval fixes | act | 29 | 47 | 45 | 43 | 0 | 0 | 0 | 0 | 0 |
| after, eval fixes | status | 9 | 364 | 36 | 36 | 0 | 0 | 0 | 0 | 0 |
| after, eval fixes | digest | 2 | 107 | 96 | 96 | 0 | 0 | 0 | 0 | 0 |
| after, eval fixes | repair | 1 | 50 | 38 | 38 | 0 | 0 | 0 | 0 | 0 |
| after, eval fixes | ack | 2 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 0 |
| after, eval fixes | other | 3 | 73 | 73 | 70 | 0 | 0 | 0 | 0 | 0 |

Mean prose words after / before (logs all): act 45/111 = 0.41, status 36/79 = 0.46, digest 96/241 = 0.40, repair
38/114 = 0.33, ack 5/33 = 0.15; half met for every type. Against replay-before the digest is 96/186 = 0.52: the two
digest replies in this run added a "think: frozen" guess and an unsent-text note (both allowed by the rules), so the
two-reply digest mean moves 79 ↔ 96 between runs.

## After the second eval fixes and the no-clock amendment (2026-11-07, 11:10–11:14 AM ET run)

Agent file at commit d2a7de6 (acting replies carry no clock time, repair text unquoted and the redo its read-back line
alone, a digest pane with a read-back line gets only that line). Its 39/39 run is saved in
`plans/research/replay-after-1107c`; `python3 -I scripts/word_audit.py replay plans/research/replay-after-1107c`. The
script now also counts replies with a clock time outside the table (last column); on the previous run
(`replay-after-1107`) that column read act 27 of 29, repair 1 of 1.

| set | type | replies | mean words | mean prose words | median prose | reading line | fact twice | prose+bullets | promise | bold | clock time |
|---|---|---|---|---|---|---|---|---|---|---|---|
| after, no clock | act | 29 | 43 | 41 | 38 | 0 | 0 | 0 | 0 | 0 | 1 |
| after, no clock | status | 9 | 371 | 36 | 37 | 0 | 0 | 0 | 0 | 0 | 9 |
| after, no clock | digest | 2 | 102 | 81 | 81 | 0 | 0 | 0 | 0 | 0 | 2 |
| after, no clock | repair | 1 | 37 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| after, no clock | ack | 2 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| after, no clock | other | 3 | 67 | 67 | 70 | 0 | 0 | 0 | 0 | 0 | 0 |

Mean prose words after / before (logs all): act 41/111 = 0.37, status 36/79 = 0.46, digest 81/241 = 0.34, repair
25/114 = 0.22, ack 5/33 = 0.15; half met for every type. The one act reply with a clock time is r24 "show me", which
describes the picture's own text ("finished at 9:18 PM"); status and digest keep their one As-of line each.

## Final run (2026-11-07, 12:59–1:03 PM ET)

Agent file and server at commit 045e533. Agent changes since the previous section:
- how-did-go: verdict verbatim, both files named.
- Digest: a pane's read-back line is the only line about it, in its part.
- A planner's folder question stays the user's.
- The proposal repeats no fact above it.
- No text before or between calls.

Server changes:
- A cross-window move into a missing slot is reported as done.
- `status_line` on `assistant_panes`.

The run is the second of two 39/39 runs in a row. It is saved in `plans/research/replay-after-1107d` (both logs in
`full-run.log`). Command: `python3 -I scripts/word_audit.py replay plans/research/replay-after-1107d`

| set | type | replies | mean words | mean prose words | median prose | reading line | fact twice | prose+bullets | promise | bold | clock time |
|---|---|---|---|---|---|---|---|---|---|---|---|
| after, final | act | 29 | 39 | 37 | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| after, final | status | 9 | 372 | 38 | 38 | 0 | 0 | 0 | 0 | 0 | 9 |
| after, final | digest | 2 | 111 | 90 | 90 | 0 | 0 | 0 | 0 | 0 | 2 |
| after, final | repair | 1 | 31 | 19 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| after, final | ack | 2 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| after, final | other | 3 | 48 | 48 | 44 | 0 | 0 | 0 | 0 | 0 | 0 |

Mean prose words, after / before (logs all). Half met for every type:

| type | after / before | ratio |
|---|---|---|
| act | 37/111 | 0.33 |
| status | 38/79 | 0.48 |
| digest | 90/241 | 0.37 |
| repair | 19/114 | 0.17 |
| ack | 5/33 | 0.15 |

- Promise: the column now also catches "Next I'll …", the r12 reply EVAL.md flagged. 0 replies.
- Clock time: no act, repair or ack reply has one in this run (r24 "show me" left out the picture's times this time).
- Status and digest keep their one As-of line each.
