# What to show the author in place of the claims page

Answers: why the judge claims page told the user nothing, what Anthropic says about a person checking an LLM judge or AI-written code, what page replaces the claims page, which commits and files feed it.

Researched 2026-12-14 12:57-1:00 PM ET.

## What the claims page shows and leaves out

- Shows: 10 confirmed and 10 rejected claims from intermediate kept builds (bc2ca26, 6e98a21 and others), newest first, each with quoted lines, the judge's claim, what it wanted, the second reader's reason, and "still in today's code" or "fixed since" (`plans/loop/claims.html`, `plans/phone/01-claims-p1.png`).
- Leaves out: any before/after; the scale of the change (71 confirmed majors to 1; 0.5.14's 2,106-line `core.ts` and 1,983-line `main.ts` split into 28 modules); an answer key for the rejections; the 334 minors still open. Several claims are about code since changed; `scoring.ts` lines 211-214 appears as both confirmed claim 5 and rejected claim 1.

## What is on disk to show

- `plans/loop/page.html` (1.96 MB): round page, "Start" through "Round 7: candidate 2 kept, score 1"; 71, 52, 52, 9, 6, 1, 0, 1.
- `plans/loop/faults.md`: per-module verdict on 65fb3f6, the confirmed-major count and one line from each of 3 judges for each of 28 modules.
- `plans/loop/faults.tsv`: confirmed majors only. Columns: set, piece, judge, part (file:line plus quoted line), wanted, shown, confidence. Rows per set equal its score: 71 for `0.kept` (baseline), 1 for `7.2`, 2 for `confirm-1`. The baseline's 71: pip-marks 9, step 8, scoring 8, items 6, fitted 6, bonus-ask 5, hud 4; confidences 2:5, 3:45, 4:15, 5:6.
- `plans/loop/results.tsv`: one row per candidate with the fault in plain words; one line per fix for rounds 1-7.
- Minors: in `plans/loop/round-N/cand-K/judge-J/reply-*.txt` (`FAULT=` lines) and `result.json`. The kept best (`round-7/cand-2`) carries 334 minor and 7 major FAULT lines over 3 judges; 1 major confirmed.
- `git diff --stat 61b8257 65fb3f6 -- src/draft`: 24 files, +112/-269 (the loop's own work).
- No tag `mod-v0.5.14` (newest is `mod-v0.5.0`). 0.5.14 is commit ed91c77 (`core.ts` 2,106 lines, `main.ts` 1,983). Then 1f862cc (core.ts split), c7f948a (main.ts split, probes removed), cfe1f69 (0.5.15), 61b8257 (loop baseline). ed91c77 to 65fb3f6 on `src/draft`: 45 files, +3,839/-4,894. The pre-loop split is the change a reviewer would notice most and no page shows it.
- `plans/phone/02-call-p1..p5`, `03-hud-p1..p4`, `04-step-p1..p11`: phone pages of `call.ts`, `hud.ts`, `step.ts`.

## Anthropic's guidance

- "Demystifying evals for AI agents" (https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): "You won't know if your graders are working well unless you read the transcripts and grades from many trials."; "LLM-as-judge graders should be closely calibrated with human experts to gain confidence"; "Once the system is robust, it's sufficient to use human review only occasionally."; "20-50 simple tasks drawn from real failures is a great start"; lists "Spot-check sampling" and "Inter-annotator agreement"; "Failures should seem fair: it's clear what the agent got wrong and why."
- "Harness design for long-running application development" (https://www.anthropic.com/engineering/harness-design-long-running-apps): "read the evaluator's logs, find examples where its judgment diverged from mine"; "I calibrated the evaluator using few-shot examples with detailed score breakdowns."; "I watched it identify legitimate issues, then talk itself into deciding they weren't a big deal"; "I regularly saw cases where I preferred a middle iteration over the last one."
- "Building effective agents": the evaluator-optimizer loop fits when "LLM responses can be demonstrably improved when a human articulates their feedback"; nothing on checking a judge.
- Docs, develop-tests (https://platform.claude.com/docs/en/test-and-evaluate/develop-tests): human grading "Avoid if possible"; for LLM grading "Test to ensure reliability first, then scale"; "Generally best practice to evaluate with a different model".
- Claude Code best practices (https://code.claude.com/docs/en/best-practices): "ask Claude for *evidence*: the command it ran and its output, or the screenshot. 'All tests pass' on its own tells you very little"; "A reviewer that's asked to find problems will always find *something*. If you fix every finding, you end up with extra abstraction layers and tests for cases that can't happen."; "A fresh reviewer does help, because it hasn't seen your reasoning".
- Erik Schluntz, "Vibe coding in prod" (https://lawwu.github.io/transcripts/fHWFF_pnqDk.html): "Think about verifiability and how you can know whether this change is correct without needing to go read the code yourself."; "there is not a good way to measure or validate tech debt without reading the code yourself."
- "How Anthropic secures its AI-native software development lifecycle" (https://claude.com/blog/how-anthropic-secures-its-ai-native-software-development-lifecycle): "Every approval is logged with the signals and reasoning behind it, and a risk-weighted sample is reviewed by humans."
- Unverified: an Anthropic post specifically on a person reviewing AI-written code for quality (WebSearch found only the SDLC post and secondary coverage). Unverified: Anthropic recommending blind pairwise human checks (it lists pairwise only as a model-grader method).

## What GameBanana managers look at

In order of weight: (1) the shipped bundle free of probes, stale versions and dead paths; (2) no dead or one-use code; (3) a disclosure that matches the code. They also look at the GitHub history. No manager has named comment style or naming. The bundled draft script in the vpk is what a manager opens first. Source: `plans/research/vibe-code-tells.md` "The rule", "What the managers check".

## Approaches for a non-reviewing author

1. Before/after of the worst baseline faults: 15-20 min for 8-10 items; shows the faults a reviewer would quote are gone; doubles as labels if he marks each item.
2. Module walkthrough: 30+ min for 28 modules; tells what the code is, not whether the judge is right; itself AI prose.
3. Remaining minors, ranked: about 5 min; shows what is still weak.
4. Blind A/B, old against new: about 10 min for 5-6 pairs; weakly blind since old code is recognisable.
5. Spot-reading by risk: already planned (`call.ts`, `hud.ts`, `step.ts`, a match).
6. Calibration on his own labels: 10-15 min for about 10 items; the only one that measures the judge against him; a sanity check at that size.
7. A second independent reviewer model: about 5 min; not his own check.

Recommended: 1, with each item marked by him, because it folds 6 into a phone read and matches what managers quote.

## The replacement: a "then and now" page

10 items, each marked by the user as fixed, not fixed or can't tell.

- Items 1-7: `faults.tsv` rows with set `0.kept`, confidence 5 first, then 4, one item per piece, weighted to what managers name: probes and guessed names (`pip-marks.ts:30-58`, `bonus-ask.ts:129-130`), dead or one-use code, stale names in comments. Each shows the `part` quote as at 61b8257, the judge's `shown` in one line, and the same function at the final kept best (`git show <commit>:src/draft/<file>`), lines numbered.
- Items 8-9: from ed91c77 (0.5.14), one stretch of `core.ts` or `main.ts` next to the module it became. These carry the headline: 71 to the final score; 45 files, +3,839/-4,894.
- Item 10: what is still weak: any open major plus the 3 minors most often named across the final kept best's `judge-*/reply-*.txt`.
- Ends with his tally against the judge's; a disagreement becomes a person-labelled anchor (`/home/jaxon/files/claude-config/plans/research/judge-loop-human-input.md`).

Runner-up: a blind A/B of 5-6 pairs from the same sources, order randomised, his pick compared with the judge's.

## What makes the check meaningful

- Anthropic names no count for a judge check; its one number is 20-50 tasks for an eval suite.
- Choose by risk (Anthropic) or random first, then errors (Hamel Husain, https://hamel.dev/blog/posts/llm-judge/).
- Read grades with the outputs, not summaries.
- Use disagreement to fix the judge; report TPR and TNR separately; about 30 items is a start and under 60 the numbers are wide.
- Theatre: reading only the judge's own claims with no ground truth (today's claims page); counting rejections he cannot verify; a check that never changes the judge.

Recommended: about 10 labelled before/after items as a sanity check, no agreement rate claimed, each disagreement saved as an anchor.
