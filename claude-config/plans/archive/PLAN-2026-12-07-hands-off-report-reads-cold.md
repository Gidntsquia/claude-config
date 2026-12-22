# Spec: The hands-off workflow ends with the app shown working, a report that reads cold on a phone, and its cost and time

## Ask
"I want to improve my hands-off workflow. First, review my session logs for the test MCPS assignment creator project I just made. Here is what I want:
- The report was filled with nonsense. It did not make the report in the correct format. It seems to me that the AI hallucinated
- I want the agents that need to be smart to be in opus
- When I come back, I want to actually see the app working. The report is good if I simply want a concise insight into the app, but I want more as well. Think up ways we could implement this
- Review the process as a whole. What was effective? What worked as intended? What didn't?
- Review token cost and wall time as well
- Make the report be in the orchestrator format-- concise phone screens of information"

From the earlier rounds:
- What you read: "REPORT.md"
- What made it nonsense: "Internal ids and jargon", "Too long, not concise", "Told me nothing about the app", and "I don't care about how the orchestrator did it; I care about the end result. As far as I'm concerned, the implementation could be a black box. Also, when we make edits to the agent definitions, review Anthropic's agent definitions best practices. We should already have research on it in this repo, but also check for any updates online". Reading confirmed: "Yes, app first, one run screen".
- Coming back: "Desktop first, phone too (Recommended)"
- Proof run: "A fresh handsoff run with the exact same starting prompt; I want to see how it compares". Reading confirmed: "Yes, and reuse my old answers".
- Seeing it work: "Gallery page of real outputs", "Hand off to the evaluator"; the pane on return: "Evaluator started and waiting (Recommended)"
- Models: "Leave models as is". Reading confirmed: "Yes, no model changes, nothing else".
- Effort: "Yes, efforts stay, corrected rule".
- Process fixes: "Start without me", "Checks that don't depend on chance", "Stop at first pass + reseed from the best (Recommended)".
- Agent style: "Fix the 2 citations, add all 6"
- Rendering: "Make sure you render it properly next time. Investigate why it didn't work this time and fix it for next time"

From the eval of 2026-12-07:
- "The formatting is not right by eye, and this is not what I wanted. I wanted no AI prose; I didn’t want the report hollowed out. It’s uninterpretable now"
- "The picture fix only somewhat works. The formatting is still wrong"
- "I want the main focus of the new plan to still be this plan's"

This session:
- Whose words fill the screens: "Labels and values, all filled in"
- Must tell from the report alone: "What the app does", "What input made each output", "What each check tested", "What does not work yet"
- REPORT.md layout: "Screen pictures only" with the note "This option as well as the labels we had before". Reading confirmed: "Label:value lines stay as text too".
- What the app does, value from: "My idea sentence, quoted"
- Long outputs: "Everything must be on one phone screen". Reading confirmed: "Each screen holds only what fits".
- What the evaluator shows: "Old run, fields filled in once"
- Does not work yet: "Plus findings as short titles"
- Old run's Start: "The README's install command (Recommended)"
- Old run's Input: "'Input: not recorded'"
- How you tell it is right: "Read cold on my phone (Recommended)"
- Plan order: "Yes, lead with the hands-off process"

## What to build
"Replan based on plans/EVAL.md", where the user says "I wanted no AI prose; I didn’t want the report hollowed out. It’s uninterpretable now" and "I want the main focus of the new plan to still be this plan's". Purpose, in the user's words: "The most important thing is improving the hands-off process as a whole. Those other things are components of that". Groups B–F are built and passed the last eval; group A is the open work.

## Done when
1. The user scrolls the phone pictures of the filled-in old run's `REPORT.md` once and can say what was asked for, how to start it, what each check tested and what does not work (R1–R6).
2. No picture in that scroll has a sliced line, a doubled handout or a blank stretch longer than a third of a screen (R7–R10).
3. The user picks Start in the director and is asked nothing more until the evaluator's first question; the evaluator waits in the pane and the gallery opens after "Yes" (R12–R14).
4. The last screen shows dollars, tokens and asking, waiting and working time beside run 1206-ebd5's (R19).
5. When one build passes while others still build, the others end at once (R15).

## Facts
Research ran after round 3, because the wording of group A rests on the report code and the old run's files; tier repo. `N` = `plans/research/report-replan.md`; `R` = `plans/research/mcps-run-review.md`.
- Which functions build the screens, the PNGs and `REPORT.md`, and where each field is stored: N, "Report code today".
- Why output pictures end mid-line, and the approach that ends them at a whole line: N, "Sliced pictures".
- Why blank stretches sit between screens: N, "Blank gaps".
- What run 1206-ebd5 holds and lacks (a skill, 13 criteria without `short`, 4 committed sample files, no start command): N, "Old run 1206-ebd5".
- Baseline figures, proof folder and allow rule: R, "Proof run inputs".

## Requirements
Parts from: "I wanted no AI prose; I didn’t want the report hollowed out" and the six bullets of the first message. `S` = `autopilot.sh <subcommand> --run <run-id>`.

A. The report ("no AI prose", "not hollowed out", "concise phone screens"): serves done-checks 1 and 2
1. (user, "Labels and values, all filled in") Every screen line is `Label: value`. No sentence appears except the quoted idea sentence. No value reads "not recorded" except the old run's `Input`.
2. (user, "My idea sentence, quoted") Screen 1, titled "The app", shows `Asked: "<first quoted bullet under DIRECTIVE.md's "The user's words">"`, then `Start:`, `On main:`, `Checks: <n> of <m> pass`.
3. (user, "What input made each output") Each output screen shows its title, `Input: <the gallery item's input>`, then the output.
4. (user, "What each check tested") The checks screen lists `Fail: <short>` lines first, with none `Fail: none`, then `Pass: <short>` per check. `S report` on a run whose criteria lack `short` exits non-zero naming the first such id.
5. (user, "Plus findings as short titles") `agents/checker.md` has each `finding:` and `note:` line open with a title of 8 words at most, then ` | `, then the detail, with the reason in one clause. An "Open notes" screen lists the kept build's titles; with none, `Open notes: none`.
6. (default) Under the titles: `Untitled notes: <count>` for lines without a title and `Not-done lines: <count>, NOTDONE.md`; each is left out at zero.
7. (user, "Each screen holds only what fits") An output taller than its screen ends after the last whole text line or table row that fits, followed by `More: gallery item <n>`. No line or row is cut.
8. (default) A screen PNG is 780 px wide and as tall as its content, at most 1688 px. Lines that do not fit continue on a following screen, split between lines. At most 10 screens.
9. (user, "Label:value lines stay as text too") `REPORT.md` is the title, then per screen: heading `<n> of <m>: <title>`, its lines as bullets, its screen picture. Each output appears once, inside its screen picture.
10. (default, "render it properly") `phone-shot.sh <out> md <file>` ends each part at a block edge: no picture of 844 css px or less and no text line is split across two parts.
11. (user, "Old run, fields filled in once") A scratch copy of project `/home/jaxon/files/mcps-assignment-creator` gets, for run 1206-ebd5: start `sh tools/package.sh`; a `short` for c1–c13, each a title of 60 characters at most taken from its criterion's text; gallery inputs `not recorded`. `S report` runs there; the real project is untouched.

B. Seeing the app working: serves done-check 3 (built, stays)
12. (user, "Gallery page of real outputs") The director writes 1 to 4 gallery items; after the merge `S gallery` captures each on main into `gallery/index.html`, input above output.
13. (user, "Evaluator started and waiting (Recommended)") After report and cleanup the orchestrator starts `evaluator "auto <run-id>"` in its pane.

C. The process as a whole: serves done-checks 3 and 5 (built, stays)
14. (user, "Start without me") On Start the director runs `S start` and hands the pane over with no `at`; a refused start prints the allow rule.
15. (user, "Stop at first pass + reseed from the best (Recommended)") One build passed while others are unfinished: `S stop-others` ends them. No build passed: `S round` starts every branch from the build with the most criteria passed.
16. (user, "Checks that don't depend on chance") A criterion with `"model": true` runs up to 3 times and passes on 2.
17. (user, "Fix the 2 citations, add all 6") `docs/agent-style.md` keeps its 19 rules; every agent file this plan edits follows them.

D. Models ("agents that need to be smart"): serves done-check 3 (built, stays)
18. (user, "Yes, no model changes, nothing else") Every `model` and `effort` line in `agents/*.md` stays as it is.

E. Token cost and wall time: serves done-check 4 (built, stays)
19. (user, "Yes, app first, one run screen") The last screen shows dollars, tokens, asking, waiting and working time and builds started, stopped, kept, each beside `plans/auto/baseline.json`'s figure.

F. The proof run ("the exact same starting prompt"): serves done-checks 1–5 (built, stays)
20. (user, "Yes, and reuse my old answers") `/home/jaxon/files/mcps-assignment-creator-2` keeps its one commit, `plans/auto/baseline.json` and `plans/START.md`.

## Constraints
- `autopilot.py` stays Python 3 standard library, one printed line per subcommand; cut points are measured by the capture tools (N, "Sliced pictures").
- bats tests first, tagged `feature:autopilot` or `feature:phone-pictures`; done at `test/run` ending `PASS`, plus `--only` runs it names.
- The worker starts no unattended run and leaves `settings.json` alone; installed files name no project of the user's.
- `CHANGELOG.md`, `ARCHITECTURE.md`, and the wiki steps in `AGENTS.md` after the `checker.md` edit.

## Acceptance criteria
- [ ] Done 1 / R1–R6, R11: the scratch copy's `REPORT.md` shows the quoted idea sentence, `Start: sh tools/package.sh`, 13 named checks and an "Open notes" screen; grep finds "not recorded" only on `Input:` lines and no "Check 1".
- [ ] Done 2 / R7, R8: every `report/NN.png` is 780 wide and at most 1688 tall; looked at, each output screen ends on a whole line above `More: gallery item <n>`.
- [ ] Done 2 / R9, R10: `phone-shot.sh <out> md` on that `REPORT.md`; looked at, every part shows each handout once and no line or picture split at a part edge.
- [ ] R4: a test run whose criterion lacks `short` makes `S report` exit non-zero naming its id.
- [ ] R5, R6: a test run with one titled and one untitled finding shows the title and `Untitled notes: 1`.
- [ ] Done 3–5 / R12–R16, R19: `test/run --only autopilot` ends `PASS`.
- [ ] R17, R18, R20: `git diff` changes no `model:` or `effort:` line; `agent-style.md` has 19 rules; the proof folder's three items exist.

## Amendments
- 2026-12-07 "There is a blue banner in the middle instead of the top; there are two titles in general. Send back to the worker; this isn't right"
  - [ ] (user) In the phone pictures of the old run's `REPORT.md` (`phone-shot.sh <out> md`), each screen begins with its blue banner ("<project> - n of m") at the top: no heading or bullets sit above the banner.
  - [ ] (user) Each screen's title and each `Label: value` line appears once in that scroll, not once as text and again in the picture.
    Replaces: R9's "heading `<n> of <m>: <title>`, its lines as bullets, its screen picture"
