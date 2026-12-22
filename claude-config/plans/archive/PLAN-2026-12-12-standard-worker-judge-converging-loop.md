# Spec: A standard worker/judge converging loop (hidden `judge-loop` skill), switched on per plan by the planner

## Ask
"Review the worker/judge loop we had in the terminal-pet project for drawing a Capybara. I like the results we had. Investigate how we could standardize the approach we had so that we can do similar challenging tasks with a converging loop. Also, research online for best practices and similar approachs as well as Anthropic's guidance."

- What the plan produces: "I want only the worker to have access to it, and only when the planner deems its needed. Investigate how we could do that". Reading confirmed: "Yes, that reading (Recommended)" (a skill hidden from every session's skill list; worker.md names its script by path; the planner writes a marked loop section into PLAN.md only when its rule says so; the script refuses to run without that section).
- When the planner calls for it: "I know that the Capybara needed help. I'm not sure what else will. Investigate online for things that may fit the bill", then "Option 2; I want you to see what other people have done in this vein and if they agree with that first, though" (Option 2 = "That rule, plus number tasks"). Reading confirmed: "Yes, that reading (Recommended)" (judged-by-looking rule plus a number mode, a guard check in both modes, and the planner's time-limit question serves as the user's approval to start).
- Stop rule: "Pass or time limit reached". Reading confirmed: "Yes, I set the limit".
- The judge's standard: "I can give a written description of what I want and have it be in the plan". Reading confirmed: "Yes, that reading (Recommended)" (the description in the user's words, reference material collected by the planner's researcher, nothing else from the user before the loop).
- Judge check: "Option 1, but this sounds like we're pinning to specifically drawing things that have picture references. I want this loop to work on all sorts of tasks, not just this one" (Option 1 = "Stand-in examples"). Reading confirmed: "Yes, and references are optional".
- Anchors: "Yes, we should have this. The worker makes the anchor images at the beginning". Reading confirmed: "Yes, but only at a pass".
- How to tell it is right: "Option 1 doesn't quite work for me. I won't have seen any results by the time the judge comes in since the thing won't have been made, so I can't pass in things I've rejected/passed." The proof is the planner-to-pass run on a new task with a per-round page, with the judge check and anchors as above.
- Proof task: "Option 1, let's do a slowpoke pokemon" (Option 1 = "Another terminal-pet animal"). Reading confirmed: "Yes, every animation the pets have".
- Plan order: "Lead with the loop (Recommended)".

Open: none.

## What to build
"Review the worker/judge loop we had in the terminal-pet project for drawing a Capybara. I like the results we had. Investigate how we could standardize the approach we had so that we can do similar challenging tasks with a converging loop. Also, research online for best practices and similar approachs as well as Anthropic's guidance." The review and research are done and filed under `plans/research/`; this plan builds the standard loop they point to: terminal-pet's round-13 loop as a task-neutral script that only the worker runs, and only when the planner's plan carries a loop section.

## Done when
1. In a scratch project whose PLAN.md has a `## Judged loop` section, the worker runs check, baseline, rounds and status through one script; a better candidate is kept, a worse one is reset, and the loop ends at a pass or the time limit (R1–R9).
2. Without that section the script refuses, and no session's skill list shows the skill (R10–R12).
3. Given a hard looks-judged ask, the planner asks the user for a time limit with the expected cost and writes the section; given a testable ask it writes none (R13–R15).
4. The user asks terminal-pet's planner for a Slowpoke pet with every animation the pets have, the worker runs the loop, and the user accepts the result from the per-round page and the terminal (R16–R18).

## Facts
Research ran before round 1 (the folder has files) and after rounds 1, 2 and 3 (the user's answers asked for it); tiers repo and external.

- terminal-pet's round-13 loop went from score 15 to 0 in 12 rounds (36 candidates, 5 kept, $132.63); its steps, prompts and rules: `plans/research/capybara-loop-review.md`, headings "A." and "Stop rule and anti-gaming rules". The model to copy is `/home/jaxon/files/terminal-pet/scripts/capy_panel.py` with `capy_panel_prompt.txt` and `capy_panel_filter.txt`.
- General parts versus per-task slots: `plans/research/capybara-loop-review.md`, heading "C.".
- The passing capybara set re-judged at 6 and 6, so a single pass is noisy: same file, heading "B.".
- The worker cannot start a judge subagent; judges are headless `claude -p` calls from a script: `plans/research/converging-loop-repo-fit.md`, heading "What exists today".
- No per-agent skill setting exists; the run-agent precedent (hidden skill, script named by path) and the test constraints on worker.md and planner.md: `plans/research/loop-skill-gating.md`, headings "A." and "This repo today".
- In a worker session the usage guard allows 30 headless launches a day and 2 at once, blocks a script whose text lacks `--max-budget-usd` or `--max-turns`, and only the user can lift it: `plans/research/loop-skill-gating.md`, heading "Usage guard and headless launches".
- The planner's three-part rule and what a judge can perceive: `plans/research/judge-loop-task-fit.md`, headings "B." and "C.".
- Existing tools put a judge and a fixed number behind one score with a guard command: `plans/research/loop-tools-precedent.md`, heading "B.".
- Anthropic's guidance (separate judge, fixed criteria, calibration, not worth it within solo ability; `/goal` cannot see images): `plans/research/converging-loop-outside.md`, heading "D.".
- What a per-round page shows and why anchors: `plans/research/loop-proof.md`, heading "B.".
- A worker files a failing verdict as a blocker unless told otherwise: `plans/research/converging-loop-repo-fit.md`, c16 bullet.
- Unverified: the wording of the docs page's LLM-grading tips (WebFetch of `https://platform.claude.com/docs/en/test-and-evaluate/develop-tests` read 100,000 of about 152,000 characters); no requirement rests on it.

## Requirements
Parts from: "standardize the approach we had so that we can do similar challenging tasks with a converging loop"

A. The loop script: serves done-check 1
1. (default) `skills/judge-loop/scripts/judge-loop.py`, python3 stdlib, has subcommands `check`, `baseline`, `cand`, `round`, `history`, `status`, `page`; each prints one line and keeps its state under the project's `plans/loop/`.
2. (user, "That rule, plus number tasks") The `## Judged loop` section's `Mode:` line is `judge` or `number`; both produce one score per candidate, lower is better, written to `plans/loop/results.tsv` with commit, verdict `keep|discard`, cost and ET time.
3. (default, from round 13) `cand K "<fault>" "<change>"` commits candidate K on its own branch and runs the section's `Capture:` command, which writes the files to be judged; a round holds 3 candidates.
4. (default, from round 13) Judge mode: each candidate goes to 3 fresh headless judges (`--model opus --effort medium --max-budget-usd 6 --max-turns 40 --tools ""`, neutral folder, 2 at once), given the description, the captured files and any references.
5. (default, from round 13) A judge replies `OVERALL=` and zero or more `FAULT=<wanted> | <shown instead> | <part> | major|minor | <confidence 1-5>`; a second fresh call answers `CONFIRM|REJECT` per claimed major; score = confirmed majors over the 3 judges.
6. (default) Number mode: score is the one number the section's `Metric:` command prints, negated when `Direction: higher`; pass is reaching the section's `Target:`; no judge runs.
7. (user, "a guard check in both modes") `round` keeps the lowest-scoring candidate only if its score is below the kept best's and the section's `Guard:` command exits 0; otherwise git returns to the kept best.
8. (user, "Pass or time limit reached") `round` refuses once the section's `Time limit:` has elapsed since `baseline`, printing `stopped: time limit, kept best <commit> score <n>`; judge-mode pass is score 0, subject to R9.
9. (user, "Yes, but only at a pass") At a judge-mode pass the candidate and the anchors are judged once more; the pass stands only if the candidate scores 0 again, every known-wrong anchor fails and no reference anchor has a confirmed major.

B. Access: serves done-check 2
10. (user, "Yes, that reading") `skills/judge-loop/SKILL.md` carries `disable-model-invocation: true` and describes the section's lines, each subcommand and the order check → baseline → rounds.
11. (user) Every subcommand exits 2 with `refused: plans/PLAN.md has no "## Judged loop" section` when the project's plan lacks that heading.
12. (user) `agents/worker.md` gains one passage: when the plan has `## Judged loop`, run `~/.claude/skills/judge-loop/scripts/judge-loop.py` as its SKILL.md says; a failing verdict is the next task, and only a pass or the time limit ends the loop.

C. The planner's call: serves done-check 3
13. (user, "That rule, plus number tasks") `agents/planner.md` gains the rule: write `## Judged loop` in judge mode when the result is judged by looking or reading, no test or number decides it, and a judge can perceive it as files; in number mode when a fixed number decides it.
14. (user, "Yes, I set the limit") Before writing the section the planner asks the user for the time limit in a menu that gives the expected cost per round; an answer declining it means no section.
15. (user, "Yes, that reading") The section carries `Mode:`, `Wanted:` (the user's description, word for word), `Capture:`, `Guard:`, `Time limit:`, and where they apply `References:` (paths the researcher collected; optional), `Metric:`, `Direction:`, `Target:`.

D. Judge check and anchors: serves done-checks 1 and 4
16. (user, "The worker makes the anchor images at the beginning") Before `check` the worker puts anchors in `plans/loop/anchors/`: `wrong-*` (its first attempt deliberately damaged, and an off-subject item) and, when references exist, one `ref-*`.
17. (user, "Stand-in examples"; "references are optional") `check` passes when every judge fails each `wrong-*` anchor and confirms no major on a `ref-*` anchor; on a miss it prints which, and the worker tightens the judge prompt and reruns; then prompt hashes are frozen and logged on every results row.

E. The per-round page: serves done-check 4
18. (user, "per-round page") `page` writes `plans/loop/page.html`: per round the kept result beside the references, the judges' confirmed faults, candidates kept and discarded, cost and time, and at a pass the anchors' re-judged verdicts; with no references, the result alone.

also, built after the above: a `judge-loop` row in `test/features.txt` with quick tests driven by a stand-in `claude`; the `ARCHITECTURE.md` Parts row and decision line; `CHANGELOG.md`; `agents/README.md` and `agents/USAGE.txt` mentions; `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes` if a quoted agent line changed.

## Constraints
- Python 3 stdlib and bash, as the repo's other skill scripts; tests in bats under `test/quick/` with fixtures in `test/fixtures/judge-loop/`, added first and seen to fail; a change is done at `test/run` ending `PASS <n> tests`.
- No judge sees another candidate, an earlier round, a score, or any word that a set is new or revised.
- `settings.json` and `hooks/usage-guard/` stay untouched; they are the user's.
- No installed file names terminal-pet, the capybara or Slowpoke (`test/quick/installed-text.bats`).
- planner.md keeps passing `test/quick/agent-prompts.bats` (no agent-style text, named paths exist).
- The Slowpoke run happens in `/home/jaxon/files/terminal-pet` from a plan its own planner writes; this plan's worker builds nothing there.

## Acceptance criteria
- [ ] Done 1 / R1–R3: in a scratch git project with a section, each subcommand prints one line and `plans/loop/results.tsv` gains a row per candidate.
- [ ] Done 1 / R4–R5: with a stand-in `claude` returning set replies, the score equals the confirmed majors and the judge command line carries the flags in R4.
- [ ] Done 1 / R6: with `Mode: number`, no `claude` is started and the score follows the metric command and direction.
- [ ] Done 1 / R7: a lower score with a passing guard moves the kept commit; a lower score with a failing guard, or a higher score, leaves git at the kept best.
- [ ] Done 1 / R8–R9: with the time limit elapsed `round` prints the `stopped:` line; a score-0 candidate whose re-judging scores above 0 is not reported as a pass.
- [ ] Done 2 / R10–R12: the installed SKILL.md has the frontmatter line; the script exits 2 with the `refused:` line in a project without the section; worker.md names the script path and the test for named paths passes.
- [ ] Done 3 / R13–R15: `agents/planner.md` holds the rule, the time-limit question and the section's line names; `test/run` ends `PASS`.
- [ ] Done 1 / R16–R17: `check` with a stand-in judge that passes a `wrong-*` anchor prints which anchor missed and exits non-zero; after a clean check every results row carries the prompt hashes.
- [ ] Done 4 / R18: `page` on a recorded two-round state writes a page showing both rounds, their faults, kept and discarded candidates and cost.
- [ ] Done 4 (evaluator, with the user): the Slowpoke run in terminal-pet reaches a pass or the time limit and the user says whether the result is accepted.
