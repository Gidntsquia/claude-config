# Spec: The hands-off workflow ends with the app shown working, a short report about the app, and its cost and time

## Ask
"I want to improve my hands-off workflow. First, review my session logs for the test MCPS assignment creator project I just made. Here is what I want:
- The report was filled with nonsense. It did not make the report in the correct format. It seems to me that the AI hallucinated
- I want the agents that need to be smart to be in opus
- When I come back, I want to actually see the app working. The report is good if I simply want a concise insight into the app, but I want more as well. Think up ways we could implement this
- Review the process as a whole. What was effective? What worked as intended? What didn't?
- Review token cost and wall time as well
- Make the report be in the orchestrator format-- concise phone screens of information"

- What you read: "REPORT.md"
- What made it nonsense: "Internal ids and jargon", "Too long, not concise", "Told me nothing about the app", and "I don't care about how the orchestrator did it; I care about the end result. As far as I'm concerned, the implementation could be a black box. Also, when we make edits to the agent definitions, review Anthropic's agent definitions best practices. We should already have research on it in this repo, but also check for any updates online". Reading confirmed: "Yes, app first, one run screen".
- Coming back: "Desktop first, phone too (Recommended)"
- Proof: "A fresh handsoff run with the exact same starting prompt; I want to see how it compares". Reading confirmed: "Yes, and reuse my old answers".
- Seeing it work: "Gallery page of real outputs", "Hand off to the evaluator"; the pane on return: "Evaluator started and waiting (Recommended)"
- Models: "Leave models as is". Reading confirmed: "Yes, no model changes, nothing else".
- Effort: "None of these agents are really long-running. Maybe the builder, but Im not sure. Check your work again on this matter". Reading confirmed after the re-check: "Yes, efforts stay, corrected rule".
- Process fixes: "Start without me", "Checks that don't depend on chance", and "Review online for people who have implemented similar hands-off systems. I like the idea of failed builders being pruned, and new builders being spawned from the passing builder of the last generation". Form chosen: "Stop at first pass + reseed from the best (Recommended)".
- Agent style: "Fix the 2 citations, add all 6"
- Plan order: "The most important thing is improving the hands-off process as a whole. Those other things are components of that". Reading confirmed: "Yes, that reading".

## What to build
"I want to improve my hands-off workflow. First, review my session logs for the test MCPS assignment creator project I just made." Purpose, in the user's words: "The most important thing is improving the hands-off process as a whole. Those other things are components of that". The review itself is written: `plans/research/mcps-run-review.md`.

## Done when
1. The user picks Start in the director and is asked nothing more until the evaluator's first question (R8, R10).
2. On return the evaluator is waiting in the pane; after "Yes" the gallery of real outputs opens in Firefox (R7, R8).
3. `REPORT.md` and its screens: at most 10, about the app, in plain words, no cut line, no build or criterion id (R1–R5).
4. The last screen shows dollars, tokens and asking, waiting and working time beside run 1206-ebd5's (R15, R16).
5. When one build passes while others still build, the others end at once (R11).

## Facts
Research ran before round 1 (the user asked for the review first) and after rounds 1, 3 and 4 on his instructions; tiers repo and external. `R` = `plans/research/mcps-run-review.md`.
- Why the old report misled and which code wrote each line: R, "The report".
- What worked and what did not: R, "The process"; tokens, dollars and times: R, "Cost and wall time".
- The idea sentence, the old answers' files, the baseline figures, the allow rule and the proof folder: R, "Proof run inputs".
- The six style additions, the two dead citations and the effort re-check: R, "Agent definition guidance".
- What `survey`, `cmd_judge` and `cmd_round` do today: `plans/research/hands-off-systems.md`, "autopilot.py today".

## Requirements
Parts from: the six bullets of the first message. `S` = `autopilot.sh <subcommand> --run <run-id>`.

A. The report ("filled with nonsense", "concise phone screens"): serves done-check 3
1. (user, "Yes, app first, one run screen") `S report` writes, in order: what was built and how to start it; one screen per gallery item; what was checked; does not work yet; the run. At most 10 screens, 60 words each.
2. (user, "Internal ids and jargon") No screen or `REPORT.md` line holds a builder, checker or criterion id, a check command or a worktree path. Text wraps; no line is cut.
3. (default) The first screen prints the kept build's `S finish --what "<25 words at most>" --start "<command>"`; the checker fails a build where either is untrue.
4. (default) "What was checked" prints each criterion's `short` field with pass or fail; the director writes `short` (60 characters at most) and `S validate` refuses any other.
5. (default) "Does not work yet" lists failed criteria by `short`, the kept build's checker findings and its not-done lines; with none it reads "Nothing known". Discarded builds add no line.
6. (user, "REPORT.md") `REPORT.md` is the same screens as text, each with its picture link. A run without the new fields (1206-ebd5) still reports: whole criterion text, its `screen` captures as gallery items.

B. Models ("agents that need to be smart"): serves done-check 1
7. (user, "Yes, no model changes, nothing else"; "Yes, efforts stay, corrected rule") Every `model` and `effort` line in `agents/*.md` stays as it is.

C. Seeing the app working: serves done-check 2
8. (user, "Gallery page of real outputs") The director writes 1 to 4 `gallery` items in `criteria.json` (title, input text, a `screen` of the output); `S validate` refuses none. After the merge `S gallery` captures each on main into `plans/auto/<run-id>/gallery/index.html`, input above output.
9. (user, "Evaluator started and waiting (Recommended)") After report and cleanup the orchestrator, having read `screens.txt` and no picture, starts `evaluator "auto <run-id>"` in its pane. With that prompt the evaluator takes its Ask from `DIRECTIVE.md`, criteria from `criteria.json` and items from the gallery, on the desktop path.

D. The process as a whole: serves done-checks 1 and 5
10. (user, "Start without me") The director's Start option names the command it runs; on Start it runs `S start` and hands the pane over with no `at`, by the Bash fallback if the tool errors. If `start` is refused it prints the allow rule and ends.
11. (user, "Stop at first pass + reseed from the best (Recommended)") When one build has passed its commands and checker while others are unfinished, `status` prints `next: stop-others`; `S stop-others` ends them and `next` is merge. Two builds already passed go to the judge.
12. (same) When no build passes, `S round` starts every builder's branch from the build with the most criteria passed (tie: lowest number) and tells builder k to begin with its finding k, wrapping.
13. (user, "Checks that don't depend on chance") A criterion with `"model": true`, set by the director on any check that starts a model, runs up to 3 times and passes on 2. `director.md` says to prefer fixed inputs.
14. (user, "Fix the 2 citations, add all 6") `docs/agent-style.md`: rules 7 and 8 cite the memory page's quote; the six additions become rules 14–19, worded as in Facts. Every agent file this plan edits follows all 19.

E. Token cost and wall time: serves done-check 4
15. (default) When a headless job ends, autopilot stores its log's `result` cost, duration, turns and model in `state.json`; `S report` adds the tokens of the project's interactive sessions from `created` to report time, each message id once.
16. (user, "Yes, app first, one run screen") The run screen shows dollars, tokens, asking time (created to start), waiting (start to first launch, plus limit waits), working (first launch to merge) and builds started, stopped, kept; with `plans/auto/baseline.json`, that run's figures beside them.

F. The proof run ("the exact same starting prompt"): serves done-checks 1–5
17. (user, "Yes, and reuse my old answers") The proof folder (assumed name, in Facts) exists with one commit, `plans/auto/baseline.json` holding the baseline figures, and `START.md`: the idea sentence, the user's old answers quoted, the allow rule, and `claude --agent director`.

## Constraints
- `autopilot.py` stays Python 3 standard library, one printed line per subcommand; agent files follow `docs/agent-style.md`.
- bats tests first, tagged `feature:autopilot`; R1 and R2 replace the layout test's 60-character rule; done at `test/run` ending `PASS`.
- The worker starts no unattended run and leaves `settings.json` alone; installed files name no project of the user's.
- `CHANGELOG.md`, `ARCHITECTURE.md`, and the wiki steps in `AGENTS.md`.

## Acceptance criteria
- [ ] Done 3 / R1, R2, R6: `S report` on a scratch copy of run 1206-ebd5 gives at most 10 screens; grep finds no "…", `c1`, `b3` or `/wt/` in `REPORT.md`.
- [ ] R3–R5: a test run with one failed criterion and a discarded build shows the failure by `short` and nothing from the discarded build.
- [ ] Done 2 / R8, R9: a test run leaves `gallery/index.html` and the fake run-agent records `evaluator "auto <run-id>"`.
- [ ] Done 1 / R10: a test with a refused `start` prints the allow rule; `director.md` hands over with no `at`.
- [ ] Done 5 / R11, R12: tests show `next: stop-others` then merge, and a no-pass round starting every branch at the best build's commit.
- [ ] R13: a model check failing once in three passes; failing twice fails.
- [ ] R7, R14: `git diff` changes no `model:` or `effort:` line; `agent-style.md` has 19 rules.
- [ ] Done 4 / R15, R16: a test run's last screen shows dollars, tokens, three times and the baseline.
- [ ] R17: the folder, `baseline.json` and `START.md` exist.

## Amendments
- 2026-12-07 "I don't like AI prose. I want none of it" / asked which text: "Every written sentence"
  - [ ] (user) The report screens and `REPORT.md` hold no written sentences: only titles, the real outputs, pass/fail per check, the start command and the run's numbers. Seen on the phone screens of run 1206-ebd5's report.
    Replaces: R1's "what was built" sentence, R3's `--what` text on the first screen, the gallery screens' captions and R4/R5's whole-sentence criterion text.
- 2026-12-07 "Make sure you render it properly next time. Investigate why it didn't work this time and fix it for next time"
  - [ ] `phone-shot.sh <out> md <file.md>` shows the pictures a `.md` links by relative path (e.g. `![screen 1](report/01.png)` in a run's `REPORT.md`): no broken-image icons in the PNG. Observe: render run 1206-ebd5's `REPORT.md` and see screen 1's picture under its heading. (Cause found: the page is written to a `mktemp -d` folder, so relative links resolve there.)
