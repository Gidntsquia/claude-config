# Where the user got annoyed in 21 planner sessions (2026-12-11 to 2026-12-16), and which planner lines caused it

Answers: where the user overrode or corrected the planner in recent sessions; which planner.md and researcher.md limits were hit; what enforces the 3-researcher cap; wording changes per cause.

Researcher run of 2026-12-16, 9:36–9:38 AM ET. Line numbers are the working tree's `agents/planner.md` and `agents/researcher.md`. Scripts and raw extracts: `/tmp/claude-1000/s/361968568983/scratchpad/scan.py`, `detail.py`, `d3.py`, `d1.txt`–`d5.txt` (scratch; may be gone).

## Sessions

The "new planner" is commit 8d0271c (12-11 8:38 PM ET); ac914d0 (12-12 10:31 AM) added the Judged loop section; the pilot and labelling rules (L226–238, L241) are uncommitted. 21 planner sessions since, under `/home/jaxon/.claude/projects/` ("dsbm" = `-home-jaxon-files-deadlock-street-brawl-mod`).

| session | start–end ET | question rounds | researcher runs | plan | min to first question / to plan |
|---|---|---|---|---|---|
| dsbm/8b3014f2 | 12-16 09:07–09:34 | 1 | 12 | no | 2.8 / none |
| dsbm/451cf478 | 12-15 23:00–23:51 | 7 | 11 | yes | 6.2 / 50.3 |
| dsbm/c3c2ef50 | 12-15 17:13–17:50 | 4 | 6 | yes | 4.9 / 37.0 |
| pogo/b58116c2 | 12-15 16:54–17:05 | 2 | 4 | yes | 3.9 / 9.7 |
| dsbm/53a35d8f | 12-15 14:23–15:13 | 5 | 7 | yes | 8.8 / 50.1 |
| terminal-pet/105b7c4c | 12-15 01:27–02:13 | 4 | 9 | yes | 7.3 / 45.5 |
| dsbm/17232080 | 12-14 20:35–21:02 | 3 | 4 | yes | 5.7 / 26.8 |
| claude-config/e23d30bd | 12-14 13:28–20:47 | 6 | 8 | yes | 4.6 / 429.6 (stalled 13:49–20:30 on the 5-hour usage limit) |
| terminal-pet/fc9f7f44 | 12-14 12:46–13:07 | 3 | 4 | yes | 9.9 / 20.6 |
| dsbm/9a41570d | 12-14 12:41–13:09 | 4 | 5 | yes | 4.9 / 28.0 |
| claude-config/0aed0f44 | 12-14 12:20–12:45 | 4 | 3 | yes | 5.9 / 24.9 |

Older: dsbm/24030cb9, claude-config/9f1ae3b8, dsbm/24d9943a, terminal-pet/987b4e9a, dsbm/fdc37063, claude-config/4fe7504f, dsbm/8455740b, dsbm/9ed3806e, claude-config/b5d8fbfb, terminal-pet/22018d7f (3–7 rounds, 2–7 runs, 17.9–63.6 min to plan).

Median wait: about 6 min to the first question (2.8–9.9), about 34 min to the plan (9.7–63.6).

## What the user typed, by session

- 8b3014f2, 12-16: 09:10 "Send out more researchers to do online research to back up any ideas you have"; 09:11 "I give you permission to increase the researcher count to 6. 3 is not a hard cap" (the planner had said "only three can run at once, so the online batch goes out the moment they report"); 09:12 "This may require multiple research rounds before sending questions to me. That's OK."; a question went out 2.8 min in while research still ran; ended without a plan.
- 451cf478, 12-15: 23:12 "I feel like our yardstick is the issue… Investigate other yardsticks…", "See previous; I also don't want to set hard caps, that's not my job. I want you to pick something backed by research", "This is not for me to decide. See previous"; 23:14 "It's not clear that you understand my point yet; I want the advisor to be smarter…"; 23:15 "Not this. I want to try this: investigate if we can simulate…"; 23:18 "I want research first before deciding. No guesses", "I want much more research both into game files but also online for similar projects from others and what they did"; 23:21 "…Report back to me once you've thoroughly researched everything" (planner: "All three research slots are in use…"); 23:22 "Increase research slots temporarily. I give you specific permission. I want to wait less"; 23:45 "I don't understand what you mean. Explain again", "The purpose is what i said. Making the advising transcendently good"; 23:49 "This doesn't make sense… I'll just try it myself".
- c3c2ef50: 17:23 "Let's go back to the drawing board… Investigate how we can guard against…".
- b58116c2: 17:00 "Use the image to CSV project that we've already made to read the values".
- 53a35d8f: 14:35 "Back a call with research", "I want you to do online research and get back to me"; 14:53 "No, I want the planner to research online in addition to reviewing all the data we have. I simply don't want a guessed approach", "This is too in the weeds, and I don't want hard rules on these. I've set the goal, you figure out the details. Also, this is not backed by online research yet", "Do what most aligns with other people. I'm not partial to our current set up at all"; 15:11 "The main purpose is making this app more mature; both options are equally related to that".
- 105b7c4c: 01:55 "This one shouldn't need anything from me. It has the standard already-- if not, look through my past sessions", "Split by seam, no number"; 02:02 "No pilot. I want you to research best practices for coding…".
- 17232080: 20:51 "Option 2, but let's summarize them as much as we can. Research what format/style is the best…".
- e23d30bd: 13:34 "Justify an approach with research and get back to me", "Research the best resolution for this"; 13:41 "No hard cap. Do more research to find a good middle ground"; 13:46 "I want you to back your answer up with online research"; 20:33 "The most important thing is to make the planner agent definition align with our research…".
- 9a41570d: 12:56 "Research other approaches online to see what the best way forward is and then report back", "…I expect Antropic will have guidance"; 13:06 "Start it now, fable low" (cost a round that only confirmed it).
- 0aed0f44: 12:39 two menus dismissed; 12:43 "Review the original purpose of this plan. I want to improve the worker/judge loop…".
- Older: 9f1ae3b8 "None of these, give me more options", "Investigate online for things that may fit the bill", "Option 1 sounds the best, but I want our approach backed by research. Investigate", "…I don't understand the anchor line, please explain it in more detail"; fdc37063 "I don't understand…", "None of these"; 9ed3806e "Good. I want this justified by research though before it passes"; b5d8fbfb menu denied, "Drop the slowpoke…"; 8455740b "I don't need those three exact points. Just that idea"; "See previous" in 5 sessions.

## Limits that were hit

- L50, 3 researchers at once: 2 sessions (8b3014f2, 451cf478), both self-imposed and overridden by the user; afterwards 6 ran at once and nothing refused them. No session holds a "blocked by usage-guard" line.
- Researcher call budgets (`researcher.md` L15–18, L28; `planner.md` L74–77): `unverified … → budget` lines in 6 sessions; in 53a35d8f and 451cf478 the skipped items were the online comparisons the user then demanded. The planner already widened budgets when the user asked for depth ("Budget: about 30–38 calls").
- L58, later pass "is that one fact": gave serial one-topic passes; e23d30bd needed 3.
- L64, 3 open questions: raised to 4–5 when asked.
- The user asked for another research pass in 13 of 21 sessions.
- Never hit or no complaint: L99/L152 (4 questions, 4 options: a tool limit), L159, L95, L82, L210, L214, L245 (plan lengths not measured).
- The account's 5-hour usage limit stopped e23d30bd for 6.7 h after 3 parallel online researchers.

## What enforces the 3 cap

Nothing, in a planner session. `hooks/usage-guard/usage_guard.py:34` has `MAX_HEADLESS, MAX_SUBAGENTS, DAILY = 2, 3, 30`, blocking at L499–500, but `is_worker()` (L601–610) applies it only to worker sessions; `hooks/usage-guard/README.md:12-13`: "Every other session (you, the planner, the evaluator) is untouched". The limit is text only, added in 880d276 (11-15), copied from the worker guard.

## Causes ranked

1. Options offered before online or approach research; the user types "research it" (18+ typed answers, 13 sessions; 5–15 min and a round each). Lines: L28, L56 (fact list from "the first message and the skim", in practice repo facts), L58, L64; `researcher.md` L25.
2. The user is asked to decide technical details or values research should settle (7 answers, 5 sessions). Lines: L153, L155, L160 "the choice stays the user's"; L172 covers facts only.
3. The 3-researcher cap (2 sessions). Line: L50.
4. One research pass, then questions; the user wants several rounds before any question. Lines: L28, L58, L95.
5. Confirm-the-reading rounds (about 14 rounds in 10 sessions, nearly all answered "Yes, that reading"). Lines: L119–125.
6. Refocus question when the purpose is plain (5 sessions, each answered by typing, which then triggered a confirm round). Lines: L180–188 with L119.
7. Jargon and unexplained mechanisms in questions (4 sessions). Line: L150.
8. Misread purpose or side-tracking (3 sessions). Lines: L155, L174.

## Wording changes per cause

The approach that fits is a stopping rule with effort scaled to the ask (Anthropic's multi-agent research system), because every observed failure was under-research and defaults worded as facts ("is refused") were never treated as defaults.

1. L28, L56, L58: the pre-round fact list includes "which approaches exist, online and in earlier research" whenever the ask names a goal; research repeats until each round-1 option names a finding; "its list is that one fact" goes.
2. Near L153/L172: approach, threshold and value choices that research can rank are the planner's, stated as defaults; the user is asked about goals, taste and what would convince them.
3. L50: as many groups as the material falls into, scaled to the ask (one for a lookup, 2–4 for a comparison, more for an open investigation); nothing limits the planner's session.
4. L28, L95: research may run several rounds before round 1; one line tells the user research is still running.
5. L119: a confirm round only for typed answers that could lead to materially different work; plain readings go into the plan as assumed.
6. L180–186: no refocus when the first message names one purpose and the direction did not change; none right after a typed purpose answer.
7. L150: a question names no internal term without a plain gloss.
8. L174: ticked items that cost money or time are confirmed once, not given a round.
9. `researcher.md` L15–18, L28: budgets become a guide; a researcher with unanswered questions says which and why, and the planner may send another pass.

Unverified: whether plans in these sessions exceeded L245's 900 and 40 words (not measured).
