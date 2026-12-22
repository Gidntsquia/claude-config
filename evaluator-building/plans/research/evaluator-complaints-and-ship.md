# Evaluator complaints, push hand-backs and format remarks, from session logs (2026-12-17)

Answers: which issues the user has had with the evaluator and which are still unfixed, what each push hand-back to the worker cost, what "ship" has to cover, what he means by cards and which images he rejects, what he praised.

Researcher run 2026-12-17, about 12:15 AM ET, by script over `~/.claude/projects/*/*.jsonl`. Transcripts reach back to 2026-11-15 4:43 PM ET only: 112 evaluator, 194 worker, 96 planner sessions. The user's words reach the evaluator four ways (plain messages 155, queued messages 48, question answers 231 of which 116 typed, rejections 1).

## Annoyance or correction in evaluator sessions (62 messages, about 40 about the evaluator itself)

| Cause | Count |
|---|---|
| Re-asked / "See previous" | 12 |
| Wrong format or rendering of pictures | 11 |
| Push or ship he had to route elsewhere | 9 |
| Wanted to see the real thing (live, in game, the artifact, the whole report) | 8 |
| Missing context or unexplained terms in what was shown | 7 |
| Wrong or too-lenient verdict | 6 |
| Checks or questions he did not want | 5 |
| Window or opening trouble | 5 |
| Verbosity / "AI prose" (about report text being judged) | 4 |
| Slow test runs (evaluator-related) | 2 |
| Mode not followed ("Phone mlde", "Switch to phone") | 2 |

Quotes (ET date, project):

1. "It’s not rendering properly. Try again" (12-07, claude-config)
2. "Make sure you render it properly next time. Investigate why it didn't work this time and fix it for next time" (12-07, claude-config)
3. "The picture fix only somewhat works. The formatting is still wrong" (12-07, claude-config)
4. "The formatting is not right by eye, and this is not what I wanted. I wanted no AI prose; I didn’t want the report hollowed out. It’s uninterpretable now" (12-07, claude-config)
5. "There is a blue banner in the middle instead of the top; there are two titles in general. Send back to the worker; this isn’t right" (12-07, claude-config-plans)
6. "This evaluator formatting isn’t showing up right on my phone. Try again" (12-09, run-agent-skill-improver)
7. "What is Y1 and Y2 for each approach? I don’t see it here. Also this isn’t the phone picture report format that I wanted" (12-09, deadlock-street-brawl-mod)
8. "See previous— this is not what I want. And just show me the whole report instead of 1 at a time" (12-10, deadlock-street-brawl-mod)
9. "These images are not in the proper phone format. Review and try again" (12-16, claude-config)
10. "I also want the report to be in the new format that we're working on in the new workflow that we implemented in the last plan" (12-06, claude-config)
11. "I wanted the evaluator to use this new report format that we’ve been working on here—has that been baked in to the default?" (12-09, claude-config-plans)
12. "This is unclear; it's filled with shorthand that I am not privy to" (12-08, claude-config)
13. "the numbers in the table are not sensible to me since they use variable name headers and have no units" (12-16, deadlock-street-brawl-mod; the evaluator built the table)
14. "What is the yard stick that we’re measuring on?" (12-09, deadlock-street-brawl-mod)
15. "How do i install it? What are the “clicks above”?" (12-06, deadlock-street-brawl-helper)
16. "I didn’t ask for this" (12-09, claude-config-plans)
17. "Also, I want to evaluate the newest release—I’ve already checked these. I was the one who played the game." (12-07, deadlock-street-brawl-helper)
18. "Change verdict to ship; I dont care for the remaining criterion" (11-15, planner-building)
19. "And this wasn’t the focus of the plan." (11-15, run-agent-skill-improver)
20. "This slowpoke totally doesn’t look right and shouldn’t have passed" (12-12, claude-config)
21. "Slowpoke wasn’t made, so this is a fail. I also don’t see the heron picture we ended up making" (12-12, claude-config)
22. "That one didn't fail; it was user input that hid it" (11-17, evaluator-building)
23. "No, its not done yet. Explain" (11-19, assistant-agent)
24. "Window helpers shouldn't refuse to open while I have deadlock open. Try again" (12-06, claude-config)
25. "It's not loading. Try again" (12-07, claude-config)
26. "Also, I don't want the long test suites to run. They take way too long and are not necessary for this" (12-05, claude-config)
27. "The test runs take way too long. It should be fast or removed" (12-14, terminal-pet)
28. "I need to see it in game" (12-08, deadlock-street-brawl-helper; typed twice)
29. "There is an artifact. I allow you to use the artifact tool to look it up" (12-11, token-experiment)
30. "Have the changes been pushed? I still see comments in src on gitjib" (12-15, deadlock-street-brawl-mod)

## About the evaluator, typed in other sessions (12)

1. "When the evaluator finishes and its verdict is to replan, it says to run the planner in opus for some reason." (11-17)
2. "I want to change the evaluator never open VS Code-- it's too laggy and it tends to fail for various reasons unique to VS Code." (11-18)
3. "Im missing the terminal pet on the top left. Open the evaluators for the planner and worker" (11-18)
4. "The current planner/worker/evaluator workflow is great. But, it requires that I keep a large amount of context on the project in my own mind" (12-05)
5. "When I come back, there should be concise screens of information. Like information bites. Read through my session logs for when the evaluator has done this in the past." (12-05)
6. "Make the report be in the orchestrator format-- concise phone screens of information" (12-07)
7. "Everything must be on one phone screen" (12-07)
8. "Autopilot's end-of-run report (Recommended), Evaluator's questions and EVAL.md" (12-08, planner pick)
9. "Phone picture sized report that we've been developing in the claude-config repo" (12-09)
10. "Picture report that we’ve been working on for the orchestrator in Claude-config repo" (12-09)
11. "Run the evaluator in the right spot in phone mode" (12-09)
12. This plan's own first message (12-17).

## Push hand-backs

Five worker sessions started only or mainly to ship after the evaluator passed the work:

| When (ET) | Project | User's words | Work | Cost |
|---|---|---|---|---|
| 12-11 9:23 PM | rag-investigation | "I want it shipped" / "Both" | commit the planner patch into claude-config, `git merge --ff-only rag-report` | 17 turns, 6.7k out, 670k cache-read |
| 12-14 1:08 PM | terminal-pet | "Ship it" / "Run cargo install and push once the checks pass" | `cargo install --path .`, 2 commits, `git push origin main` | 86 turns, 36k out, 6.9M cache-read |
| 12-15 1:23 AM | deadlock-street-brawl-mod | "I want it pushed. Send to the worker" | fetch, `git push origin master:main`, CI watched with `gh` | 24 turns, 6.2k out, 886k cache-read |
| 12-16 3:59 PM | claude-config | "I want it pushed--send to worker to do that", later "I want my remote and local git stuff merged properly" | merge the diverged remote, push main and the wiki; first push denied | 47 turns, 23k out, 2.8M cache-read, 2 h 13 min |
| 12-16 6:14 PM | deadlock-street-brawl-mod | "push main and the wiki with the worker" | push master to origin main, push tag mod-v0.5.20, push the wiki repo | 6 turns, 1.4k out, 194k cache-read |

Total: 180 turns, about 74k output, 11.4M cache-read and 0.51M cache-write tokens, plus one user round trip each. In hand-backs 1–4 the evaluator wrote the ship steps into a PLAN.md amendment with verdict "rerun worker".

What the evaluator replied when asked to ship:

- 12-09: "All the run-agent work is already committed... It isn't pushed, and I haven't committed anything more, because I'm not allowed to commit or push."
- 12-11: "The work goes back to the worker to ship it, because I'm not allowed to commit or merge."
- 12-14: "I've noted in `plans/EVAL.md` that you said "Ship it", but I didn't ship anything. My role stops at the evaluation: I can't push, install or commit." Then: "As the evaluator I'm not allowed to install or push, and that holds even when you ask."
- 12-15: "I'm the evaluator, so I can't push. You can run `git push origin master:main` yourself... Or send the work back to the worker to do it."
- 12-16: "Shipping is yours to do, since I can't commit, push or install. Build 0.5.20 is tagged `mod-v0.5.20` on your machine only."
- 12-08, unattended run: on "Yes, merge" the evaluator merged the build itself (evaluator.md L175–176 allows it).

## What "ship" involved (5 hand-backs plus 3 evaluator-handled asks)

- `git push` of the current branch: 4 (two pushed local `master` to `origin main`).
- Commit first: 3. Merge: 3 (ff-merge of a feature branch, a diverged remote/local merge, the unattended merge).
- Tag push: 1. Second wiki repo push: 2. Install step: 1 (`cargo install --path .`). CI watched: 1. GitHub Pages: 1 (automatic on push).
- None: GitHub release, `promote.sh`, version bump, changelog. Releases went through planner and worker as real work.

Smallest set that makes every hand-back unnecessary, after the user says ship/push: commit the named tracked paths; push the branch to its remote default (including local `master` → `origin main`); push tags the plan made; push a sibling wiki repo; ff-merge a feature branch; merge a diverged remote (stop on conflict); run the project's install step; watch the CI run. Guard: no force-push, no history rewrite, stop on conflict or failed checks.

## Format remarks

- "There is a blue banner in the middle instead of the top; there are two titles in general" (12-07)
- "This evaluator formatting isn’t showing up right on my phone. Try again" (12-09; right after a `text`-kind picture)
- "this isn’t the phone picture report format that I wanted" (12-09; after `md`-kind tables)
- "just show me the whole report instead of 1 at a time" (12-10)
- "These images are not in the proper phone format. Review and try again" (12-16; after `text`-kind WORKER_NOTES)
- "Show me example drafts with pictures" (12-16); "Show me the full report and then I’ll decide" (12-09)
- Praise: "The report you made here is good; I want this to be the base report style from now on for both the autopilot work flow and the planner/worker/evalautor one." (12-08 8:31 PM; 11 banner screens). "concise screens of information. Like information bites" (12-05).
- The word "cards": claude-config/plans/EVAL_NOTES.md, "put a banner with the report label and page ("REPORT A - 1 of 8") on each PNG and show one report fully before the next; unlabeled cards got mixed up."

Kinds used for pictures in the logs: screens-eval 114, md 62, html 44, text 20.

## What "cards" means

The EVAL.md phone screens that `phone-shot.sh <base> screens plans/EVAL.md` makes through md2screens.py (commits 1488470, fcad4f7, 12-09): one phone screen each, banner, title, Answer line, "NAME — n of N". The images he rejects are item pictures made with the `text` kind (numbered `<pre>`, mid-word wraps, no banner; 2 of the 3 complaints after the fix), the `md` kind with raw tables and variable-name headers, and parts of one report shown one at a time. The screens layout is the only format he praised and the only one with no complaint after 12-09.

## Which complaints were addressed

- VS Code trouble: fixed 11-18; did not recur.
- Helpers refusing while Deadlock runs (12-06): fixed by c382d7c the same day; did not recur.
- Rendering on the phone (12-07): fixed by cabccb8, 82f0b30, 5d711b9; recurred 12-09 4:25 PM, 12-09 7:04 PM, 12-16 3:49 PM.
- "New report format by default": fixed by fcad4f7 and 1488470 on 12-09 for the end screens only; 3 item-picture complaints after.
- Long test suites (12-05): a line in claude-config EVAL_NOTES only; recurred in terminal-pet 12-14.
- Push/ship: never addressed; recurs 12-09, 12-11, 12-14, 12-15, 12-16 (twice).

## Top recurring complaints, 11-15 to 12-16

1. Picture or report format: 11, latest 12-16 3:49 PM.
2. Ship/push needing another agent or the user: 9 messages in 6 sessions, latest 12-16 6:14 PM.
3. Wanting to see the real thing: 8, latest 12-16 7:13 AM.
4. Unexplained terms or missing context: 7, latest 12-16 11:56 PM.
5. Questions that miss an earlier typed answer ("See previous"): 12, latest 12-16 11:57 PM.

## Still unfixed, with likely cause

1. Ship/push: evaluator.md L14–15 bans commits, pushes and installs even when the user asks; L51 offers only a worker or planner next.
2. Item-picture format: the Phone path (L137–144) still offers the `text` kind and the `md` kind with no banner; only `screens` (L155–158) draws banner, title and Answer. The rule "never numbered text, a labelled banner per screen" lives only in claude-config/plans/EVAL_NOTES.md, so other projects never get it. L149–151 shows one part per question.
3. Wanting the real thing: L136 "nothing opens on the desktop" on the phone path.
4. Jargon and missing context: L151 caps questions at ≤25 words and one spot; evaluator-built tables keep variable names.
5. Slow tests in other projects: that rule too is EVAL_NOTES-only.

## Praise to keep

1. "The report you made here is good; I want this to be the base report style from now on…" (12-08)
2. "The report is good. Audit this critically; did it work?" (12-09)
3. "Works. I’m going to play a match now" (12-07)
4. "Yes, it works now." (12-07; re-rendered pictures)
5. "Works, 5/5" (12-11)
6. "All of these look good. Ship" (12-16; 10-draft pictures)
7. "This research was fruitful." (12-07)
8. "The current planner/worker/evaluator workflow is great." (12-05)
