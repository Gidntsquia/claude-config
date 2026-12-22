# Evaluator questions versus the user's answers, from session logs (2026-12-17)

Answers: how often the user types past the evaluator's menu and why, what he types, how he really uses an evaluator session, which question forms fit his answers, verbatim question-answer pairs.

Researcher run 2026-12-17, about 12:13 AM ET, by script over `~/.claude/projects/*/*.jsonl`. Extracts copied beside this file: `evaluator-qa-rows.txt` (all 234 pairs), `evaluator-midrun-messages.txt` (plain messages; its times are UTC).

## Sessions

- An evaluator session carries `"agentSetting":"evaluator"` in each record. 112 sessions, 2026-11-15 4:43 PM ET to 2026-12-16 11:17 PM ET: 28 in November, 84 in December. No evaluator transcripts before 11-15 (cause not checked).
- By project: claude-config 25, deadlock-street-brawl-mod 20, rag-investigation 10, run-agent-skill-improver 8, terminal-pet 7, claude-config-plans 6, deadlock-street-brawl-helper 5, slay-the-spire-advisor 5, evaluator-building 4, planner-building 4, assistant-agent-plans 3, worker-building 3, 1–2 each for 8 others.

## Answer counts

- 231 AskUserQuestion calls, 234 questions. 115 picked an option as offered, 111 typed ("Other"), 5 picked and added text, 3 dismissed. The notes field was never used.
- Leaving out "Ready?" and window-pick questions: 116 of 196 content questions (59%) were typed. Trend up: 7 of 26 Works/Doesn't-work questions typed in November, 103 of 154 in December, 54 of 80 since 12-10 (68%).

## Question types

| Type | Count | Typed |
|---|---|---|
| "Does this do what you wanted / the whole ask" (Works / Doesn't work / Not what I meant) | 102 | 66% |
| Item check "is X visible / right" (same options) | 78 | 55% |
| "Ready for me to move windows and start?" (Yes / Not yet) | 36 | 3% |
| Decision with custom action options (merge, ship, which run, count as failed) | 16 | 31% |
| "Which window is mine" | 2 | 0% |

Across all 180 three-option questions: "Works" picked 72 times, "Doesn't work" once, "Not what I meant" never. Whenever something was wrong, he typed it.

## What the typed answers are about (111, one label each)

- a defect or judgement in his own words: 46
- send back to the planner or worker, often naming the model ("fable on low"): 23
- wants to see it live, try it himself, or see more or the full report: 12
- "See previous" / "Same issue": 11
- a question back ("Explain…"): 10
- asks the evaluator to check things itself ("Audit this critically"): 4
- scope or purpose correction ("I didn't ask for this"): 4
- "Ship": 1

With several labels each over 116 typed answers: 61 give an instruction beyond the verdict (send back, ship, show, explain, test, review); 25 start positive then add a new request; 34 start with a defect; 16 list several defects. Median typed answer 68 characters.

## Why he types past the menu (several labels each, approximate)

1. No next-step option: 61. The three options are all verdicts; what he wants to say is what happens next. Main cause.
2. Options too coarse for a list of defects: 16.
3. Asked one item at a time after he had given an overall verdict: 12 ("See previous", "show me the whole report instead of 1 at a time").
4. Asked before he has looked or tried it: 12 ("I need to see it in game", "I'll try it later").
5. He does not understand the screen or jargon: 12 ("shorthand that I am not privy to", "variable name headers").
6. The question is about the wrong thing or not his ask: 10 ("I didn't ask for this", "I want to evaluate the newest release").
7. The pictures render wrong: 6.
8. Asked to confirm what he already said: about 2.

## First messages

"phone" 66 (63 of the 84 December sessions), "." 39 (23 of the 28 November sessions), "auto <run-id>" 2, a sentence 3, nothing 2. He types the path choice himself every time. The longer ones:

- ". The user has already looked at the result and said: "This is not what I asked for; replan". Record their words and give the verdict; open no windows." (11-17)
- "Change verdict to ship; I dont care for the remaining criterion" (11-15)
- "Give me the current status of this app" (12-09)

The "Ready for me to move windows and start?" question belongs to the desktop path, last used 12-14.

## Session size

Median 2 questions, 8.4 min, 3 user turns. First question a median 0.9 min after start; the session ends a median 2.8 min after the last question. Most questions: claude-config c7e181b5 (12-07, 10 questions).

## Plain messages typed mid-run

42 messages in 26 sessions. The most telling (ET):

- 12-07 1:01 PM: "- ability pips are not highlighted, or if they are they're way tougher slight\n- We should give suggestions on what ability to imbue on\n- The suggestions come up a bit too quick"
- 12-12 9:52 AM: "I've seen it live. Here's what I want:\n- Capybara visiting doesn't look right\n- Capybara animations feel unnatural and stilted even though the still frames look good"
- 12-07 8:24 PM: "I just did another game. I didn't record it this time. The app worked well. Run the reports", then "This looks good. Send back to the planner-- I want to make the first official pre-release."
- 12-14 12:20 PM: "Ship it" / "Run cargo install and push once the checks pass"
- 12-15 1:23 AM: "Have the changes been pushed? I still see comments in src on gitjib" / "I want it pushed. Send to the worker"
- 12-16 3:59 PM: "I want it pushed--send to worker to do that"
- 12-16 6:14 PM: "push main and the wiki with the worker"

Ship or push requests appear in 7 of these messages. He tests the thing himself, then dictates a bullet list or "ship/push".

## Questions he answers as offered

Logistics (Ready 34 of 36) and decisions whose options are concrete next actions (11 of 16):

- "Merge the kept build into main?" (Yes, merge / No, leave it on its branch) → Yes, merge
- "The rehearsal got 314 passed, 1 failed because main moved. Accept that and ship, or rerun the rehearsal on current main?" (Ship as is / Rerun worker) → Ship as is
- "You said the new text is too wordy. Should the worker trim it, or the planner rethink the rewrite?" → Planner rethinks it
- "For the Shiv and Solomon page, how many drafts do you want?" (5 Shiv, 5 Solomon / 10 each / 10 each, half re-rolls) → 10 each
- "I rebuilt the sit-up steps with no fill under the jaw. In 01-after-steps.png, steps 3-6: is the dark block under the head gone?" → Works

An item check about one plainly visible property gets "Works" when it passes (34 of 78), never "Doesn't work" when it fails.

## How he uses a session, as the logs show

1. He starts it and types "phone".
2. The evaluator returns phone pictures and one question within about a minute.
3. He looks at all of it, often after playing the game or watching the thing live, and sometimes reports his own test unprompted as a bullet list.
4. He answers the first question in one typed line: a verdict, then what to do next ("send back to the planner/worker (fable low)", "show me N more examples", "ship/push", "explain X").
5. Later per-item questions get "See previous" or "Works".
6. The session ends about 3 minutes after the last answer.

He uses the evaluator as a viewer and gives orders through it.

## Question forms judged against the pairs

- (a) Show every screen first, then one question whose options are next actions ("Ship it" / "Back to the worker" / "Back to the planner" / "Show me more"), with free text open for notes. Fits the 61 directive answers and 23 route-backs, and matches the decision questions he already takes as offered.
- (b) No question, wait, when the check needs him to play or see it live.
- (c) An open "what did you see?" prompt: fits defect lists, but the menu's free-text field already does this.
- (d) A multiSelect checklist: fits poorly; his item answers are corrections, and per-item menus led to "See previous".

Recommended: (a) with (b). Per-item Works / Doesn't work questions should go: their negative options were picked 1 time in 180.

## 25 verbatim pairs

Date ET, project, session id, question → typed answer. Options were Works / Doesn't work / Not what I meant unless marked.

1. 12-16 11:18 PM, deadlock-street-brawl-mod, 3f0cbb83. "I built this table from your 10:27 PM match. In 01-lag.png, does this do what you wanted: less lag, with the draft found by events instead of a poll?" → "There is a lag spike whenever the cards first come out, a card tooltip got opened on my screen by the mod without my cursor input, the decisions took too long on some of the choices, and the numbers in the table are not sensible to me since they use variable name headers and have no units"
2. 12-16 6:08 PM, deadlock-street-brawl-mod, bde6afa3. "I built a page of 20 new drafts, 10 Shiv and 10 Solomon, shown in 01-shiv-solomon-p1 to p18. Are the calls right?" → "All of these look good. Ship"
3. 12-16 5:52 PM, deadlock-street-brawl-mod, 6ed943f9. "I made the 0.5.20 page of 20 unseen drafts; drafts 11 to 20 are all re-rolls. In 01-fresh-page, are these the calls you wanted?" → "All these look good. Now show me 10 on shiv and Solomon"
4. 12-16 11:50 AM, claude-config, a655197e. "In 01-planner-research.png, lines 50 and 59: researchers sized to the ask, more rounds when gaps remain. Is this what you wanted?" → "Make sure this was written with agent definition best practices"
5. 12-16 7:12 AM, deadlock-street-brawl-mod, bff079a9. "In 01-win-model pictures, the win model beats hero-only on unseen rounds (0.609 vs 0.660). Does this do what you wanted: advice that maximizes your chance to win?" → "Show me example drafts with pictures. Send back to the worker in fable on low to do that. I want to see 10 drafts with the new model"
6. 12-16 7:41 AM, deadlock-street-brawl-mod, 239cfb91. "In 01-ten-drafts pictures, I drew ten drafts with 0.5.17's call. … Is this what you wanted?" → "I wanted Infernus and Kelvin, send back to the worker on fable on low"
7. 12-15 4:53 PM, claude-config, 2fbdaf4d. "I ran the start command in a fresh terminal. In 01-trial.png, does the planner's empty prompt appear with no trust question before it?" → "Yes. Now do the evaluation"
8. 12-15 1:27 AM, claude-config, 442f2edc. "I ran the trial's start command; in 01-trial pictures it reaches the folder-trust question. Is this trial set up the way you wanted?" → "No, it clearly didn't work. Send back to the worker, make sure it's fable"
9. 12-15 12:35 AM, deadlock-street-brawl-mod, 18910f29. "In 03-match.png, the comment-free build is ready to install. After a match on it, did plates, hover boxes, re-roll box and marks look as before?" → "I'll try it later"
10. 12-14 11:49 PM, claude-config, 136bc307. "In 01-before-after (14 parts) … Does this do what you wanted: new text no longer too wordy?" → "Looks good. I want to test it now. Set that up for me with the worker"
11. 12-14 11:43 PM, same session. "Ready for me to move windows and start?" (Yes / Not yet) → "Switch to phone"
12. 12-14 8:32 PM, deadlock-street-brawl-mod, 0104a9c9. "… In 01-then-now.png, mark items 1 to 10 (for example 1 fixed, 8 not fixed). Is the code cleaned up the way you wanted?" → "Good. Now, I want all code comments removed. I heard a researcher say this gives better results for agent coding in general. Send back to the planner"
13. 12-14 12:35 PM, deadlock-street-brawl-mod, fd0f9b59. "The code judge stopped at its 10 AM limit with one fault left. In 01-claims.png, do the confirmed and rejected claims look right to you?" → "This looks decent. The rounds took far too long, though. I want to send back to the planner and finish the loop"
14. 12-14 12:18 PM, claude-config, 59321419. "… In 01-planner-rules.png, do lines 226–228 do what you wanted: your judgements, gathered by the planner, built into the judge?" → "This doesn't seem to be written with all the agent definition guidlines listened to. Send back to the planner"
15. 12-12 10:23 PM, deadlock-street-brawl-mod, 6267c189. "I rendered the new README. In ev6-02-readme-p4.png, do How it was built and Fair play do what you wanted for asking GameBanana's managers?" → "The readme reads like an AI; we need to send it back to the worker". Next question "What makes the README read like AI…" (Emoji headings / Too long / Stiff wording / Broken HTML top) → "AI tells in the text".
16. 12-12 9:45 AM, terminal-pet, a167e36e. "… In 01-ev14-sitting.png, did the loop fix the contorted sit without your input, as you wanted?" → "Looks good, I want to see it live now"
17. 12-12 12:25 PM, terminal-pet, abe6b861. "… In rows 3-9, do the legs step with feet planted and the walk you wanted?" → "Feet and animations are better. But, the transition from sitting to walking looks weird—it feels like part of the capybara is phasing through itself. Investigate." The next question got "See previous".
18. 12-10 10:33 AM, run-agent-skill-improver, 9a772faf. "In 01-ask-handoff.png, the worker now makes the repo and .gitignore; … Does this do what you wanted?" → "Worker definition lines are too wordy. I want the agent definition guidelines reviewed and that section rewritten"
19. 12-10 10:33 AM, deadlock-street-brawl-mod, 9a0d9e5f. "I rebuilt the high-elo report as 10 phone screens. In 01-hielo-p1.png, is this short screen with the answer on top the format you wanted?" → "Explain why 0.5.9 gives worse results even though we're giving it strictly more data to work with"
20. 12-10 10:35 AM, same session. "… In 01-hielo-p6.png, does the hero list show what you wanted?" → "See previous— this is not what I want. And just show me the whole report instead of 1 at a time". The two questions after it got "See previous" and "See previous. I've seen enough".
21. 12-10 4:50 PM, rag-investigation, c49fd54f. "… screen 1 (01-catalog-p1.png) says wire the catalog in, 3 of 3 against grep's 1. Is this the trial you wanted?" → "Looks good. Let's implement the research only catalogue. I want a more expanded research planner round into the best way to do this. Send to the planner now"
22. 12-09 4:25 PM, run-agent-skill-improver, f15113b8. "In 01-replay.png, a worker told "Start the planner now" made one run call; … Does this do what you wanted from improving run-agent?" → "This evaluator formatting isn't showing up right on my phone. Try again"
23. 12-09 11:58 AM, claude-config-plans, aaf60127. "The worker took the Answer line out of the evaluator's EVAL.md layout. In 02-evalmd-format.png, line 230 is now Verdict, right under the title. Is that what you want?" → "I wanted the evaluator to use this new report format that we've been working on here—has that been baked in to the default?"
24. 12-08 8:15 PM, claude-config-plans, e352894b. "In 01-report-a PNGs (11 screens), does each screen explain in plain words what that part of the run did?" → "This looks good. Here's what I want: it seems the system worked, but we have an issue where our pruning and rebasing approach leads to the end results being nearly identical which somewhat defeats the purpose of having multiple runs at all. The report you made here is good; I want this to be the base report style from now on for both the autopilot work flow and the planner/worker/evalautor one. Let's send back to the planner now"
25. 12-07 6:27 PM, deadlock-street-brawl-helper, b6d59745. "In 02-imbue.png, does the mod do what you wanted: visible pips, imbue suggestion, plates after the cards settle?" → "Visible pips didn't show up right. Also, I want to evaluate the newest release—I've already checked these. I was the one who played the game. The worker has made a new version with fixes that I want to test"
