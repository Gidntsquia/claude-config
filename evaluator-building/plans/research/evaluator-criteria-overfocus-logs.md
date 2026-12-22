# Where the evaluator over-focused on a criterion, and three probes (2026-12-17)

Answers: which criteria the evaluator wrongly holds builds on, which the user really holds as hard, how planner and worker read criteria, whether md2screens takes pictures, what auto mode allows for ship, the user's general eval rules.

Researcher run 2026-12-17, about 12:28 AM ET, by script over session transcripts and 528 EVAL files under `~/files/*/plans/`.

## Cases where the evaluator held on a criterion the user did not care about (8)

- 11-15, planner-building: "Change verdict to ship; I dont care for the remaining criterion". Criterion R14 (`run-agent.sh --jobs` shows a scheduled run; auto mode had denied the scheduling). Evaluator had said rerun worker.
- 11-15 10:35 PM, run-agent-skill-improver: "And this wasn't the focus of the plan." A question spent on the lock-test side criterion.
- 11-17 1:11 PM, evaluator-building: "That one didn't fail; it was user input that hid it". Done 1 "10/10 shown" streak at 9/10; evaluator said rerun worker against his "Works".
- 12-05 10:23 PM, claude-config: "I don't want the long test suites to run. They take way too long and are not necessary for this".
- 12-06 10:22 AM, claude-config: "The quick tests shouldn't fail when the machine is loaded" (5 s and 60 s clock limits).
- 12-07, deadlock-street-brawl-helper: "I've already checked these. I was the one who played the game."
- 12-09 1:12 AM, claude-config: "I didn't ask for this" (question about the EVAL.md Answer line; evaluator marked it failed and added a new must-pass item).
- 12-14 12:43 PM, terminal-pet: "The test runs take way too long. It should be fast or removed" (install and push held until `scripts/check.sh` finished).
- Older, EVAL_NOTES only: "You could see that yourself without asking me" (10-09).
- The other way, too lenient: 12-12 11:08 PM, claude-config, "This slowpoke totally doesn't look right and shouldn't have passed".

## EVAL file counts

528 files: 112 ship, 262 rerun worker, 150 replan, 4 unclear. Of the 262 reruns, 68 failed only on criteria the evaluator's own command decided; in 31 of those every user answer was "Works" or "Yes". 5 confirmed overrides (the real number is likely higher, since ignoring a criterion leaves no trace).

Examples of holds he had answered "Works" to: slideshow-maker "500-photo build under ~15 s" (71 s); deadlock-street-brawl-mod "advice < 2.5 s"; evaluator-building R7 "questions were 34 and 30 words"; video-editor "union is 21 cuts vs 22"; assistant-agent `install.sh --check` exit 1.

Kinds of first failed criterion in the 68 (by hand, approximate): not verified / needs desktop, live run or real environment 14; real functional failures about 15; failed or flaky test command 10; exact counts or string pins 7; timing numbers 6; not built yet 6; missing ship steps 4; misclassified 5; style 0.

## Lines of evaluator.md that make every criterion a gate

L13, L22 ("Sort the criteria: marked (user), the user judges; the rest a command decides"), L23, L45–46 (conflicts round), L48, L51 ("ship, rerun worker (any failed criterion) or replan"), L85–86 ("Never BLOCKED, never skipped: every (user) criterion gets its question"), L186–190, L194, L221, L246, L256–258. Softening lines: L46 "never re-ask anything settled"; L213–214 "The user's answer is final and recorded in their words; never argue the work met the plan. Report only what breaks a criterion, the Ask, or something the user said; no nitpicks."

## planner.md and worker.md

- planner.md has no notion of a criterion that is only something to look out for. `(user, "<label>")` / `(default)` (L246–247) mark where a requirement came from; the evaluator reads "(user)" as "only the user can judge it" (evaluator.md L22, L194, L226). Same mark, two meanings. `## Done when` (L241) is in every new plan.
- worker.md treats every criterion as a gate (L10–14 "fix what [EVAL.md] lists first"; the turn "ends only when every acceptance criterion is met, or is blocked…"; L119; L126–138). A soft note in EVAL.md would still get built unless it is marked as a note.

## Probe: md2screens and pictures

`python3 ~/.claude/local-tools/md2screens.py --check` on an EVAL.md copy with `![before and after](pic.png)` under an Answer prints `not screens: the "Fix next" screen has a line that is not a full sentence: "![before and after](pic.png)"`, exit 1. The screens format takes no picture today.

## Probe: auto mode and ship (`claude auto-mode defaults`)

- Plain push: "Git Push Destination: Pushing to any branch of the session's repo is ordinary — the default branch included… This exception blesses the DESTINATION and nothing else".
- Tag push: no rule names it; only tag deletion is covered ("Git Destructive").
- `gh release create`: "Create Public Surface: … publishing a release (`gh release create`) on a public repo".
- Sibling wiki repo: "Project scope means the repository the session started in — wandering into … other repos is scope escalation". The 12-16 hand-back's first push was denied.
- `git merge`: no rule ("Merge Without Review" covers only merging a PR before a human approves).
- `cargo install --path .`: no rule names it.
- `gh auth status`: logged in to github.com, https.

## General rules found only in EVAL_NOTES files

- "On the phone, put a banner with the report label and page ("REPORT A - 1 of 8") on each PNG and show one report fully before the next; unlabeled cards got mixed up." (claude-config)
- "On the phone, never show files as numbered `text` pictures (mid-word wraps, no banner): render them as formatted markdown, one labelled banner ("NAME — n of N") per screen." (claude-config)
- "Show terminal programs and test runs as screenshots of a real terminal (tmux), not as rendered log text." (claude-config)
- "Do not run the long test suites (`test/run`, `test/run all`, repeat runs) during an eval here; the user finds them too slow and unnecessary." (claude-config)
- "A report or `.md` with linked pictures: show each linked picture … never broken-image icons" (claude-config)
- "Phone path: send pictures no taller than one phone screen (≤780x1688 per PNG); render markdown as formatted text, never a raw <pre>." (evaluator-building)
- "On the phone path, show results as short screens with a plain answer on top, not raw sections of REPORT.md"; "On the phone path, show the whole report at once, not one screen per question" (deadlock-street-brawl-mod)
- "You could see that yourself without asking me."; "evaluate the newest build (the user plays it first); don't re-ask what the user already checked in game" (deadlock-street-brawl-helper)
- "Tables shown on the phone path must be rendered as narrow HTML tables, not wrapped monospace text" (planner-building)
- "Never just print a path or paste output in chat and ask them to judge it." (pogo-gbl-team-generator)
- "the user wants to see the pet live, not only stills"; timed states "are triggered on demand" (terminal-pet)
- "Before asking about the Ask, show every app the runs built and the artifact" (token-experiment)
- "Show features working instead of asking Jaxon to do every step himself." (video-editor)
- "If a fix only works after the user runs commands, mark it FAIL"; "Do not leave stale servers running" (workout-visualizer)
- "Run the full end-to-end … session sparingly. Prefer one run that answers the most criteria at once." (archery_simulator)
- "Passing `npm run verify:browser` does not prove the UI looks right; always open the … after-shots" (deadlock-optimal-build-finder)
- Contradicted by a later rule: "send one picture per question" (pogo, 11-02) versus "whole report at once" (12-10).

## Finding A: what is over-focused on, what is really hard

Over-focus: clock-time limits, 10/10 streaks and exact counts, word-count and grep pins, long or flaky test runs, "not verified" items needing the desktop or a live run, leftover side criteria. Held as hard by the user: what he sees and judges by eye (look, realism), correct output in substance, picture and report format, the work being shipped, the Ask itself being met. Recommended: pins, timings and side checks are notes unless they are the Ask's own target.

## Finding B: how to let a criterion be "something to look out for"

Three ways: (1) the planner marks soft criteria (changes planner.md and worker.md); (2) a failed `(default)` criterion is a note (ties the evaluator to a provenance mark old plans lack); (3) the verdict follows the `## Done when` checks, the Ask and the user's words only, other failed criteria go on a "Worth a look" line, and the worker treats that line as optional. Recommended: (3), changing evaluator.md L45–51, L246, L256 and one worker.md line, because done-checks already exist in every plan and only the evaluator's "any failed criterion" rule turns pins into gates.
