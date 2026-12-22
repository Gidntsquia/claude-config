# A judge loop for source code (researched 2026-12-12, about 11:16 PM ET)

Answers: How to set up an LLM judge of source code so its pass means something, what the judge loop gives a judge, which anchors and references to use, which vibe-code tells go to a script, lint or the judge, what it costs.

## How the judge loop works

- Anchors: files or folders `wrong-<name>` and `ref-<name>` in `plans/loop/anchors/`, placed by the worker. `check` stops with no `wrong-*`. A `wrong-*` holds only when all 3 judges fail it; a `ref-*` only with 0 confirmed majors. Anchors are judged again before a score of 0 counts as `PASS`, not each round (`~/.claude/skills/judge-loop/scripts/judge-loop.py:646-707`, `:744`).
- 3 judges, each a fresh Opus session at medium effort with no tools, $6 and 40 turns. One more fresh session gets every claimed major, shuffled, and answers CONFIRM or REJECT against the files. Score = confirmed majors summed over the 3 judges. Minor faults never count (`:40`, `:49`, `:540-569`, `:608`).
- A judge returns `OVERALL=` and one `FAULT=<wanted> | <shown instead> | <part> | major|minor | <confidence>` line per fault. `<part>` is free text; nothing checks a file:line or a quote by script (`prompts/judge.txt`, `prompts/filter.txt`).
- `Wanted:` may run to several lines, joined until the next key line or heading; a line starting with a key name such as `- Guard:` is read as that key (`:88-99`).
- Judges are blind to candidate, round and project path. The piece (subfolder) name is shown, so it must be neutral.
- One mode per run: `judge` or `number`. A count can take part in a judge run only as a `Guard:` that must exit 0.
- Every text file is cut silently at 60,000 characters, per file (`:45`, `:354`). `core.ts` (104,699) and `main.ts` (75,930) each need 2 pieces.
- The stock prompts are written for pictures: major means "a person would notice it at a glance". For code, `plans/loop/judge_prompt.txt` and `filter_prompt.txt` are rewritten before `check`, which then locks them.

## Reference and wrong anchors

- On disk: Valve's `extracted/panorama/scripts/post_game/citadel_db_post_game_progress_ranked.js`, 54,464 bytes, JavaScript. Valve's property: a local anchor from gitignored `extracted/` only, never committed.
- Public: EarthSalamander42/dota_imba (Apache-2.0), `content/panorama/scripts/custom_game/hero_selection.js`, 37,774 bytes, last committed 2022-05-30. MNoya/DotaCraft (GPL-3.0), `building_helper.js`, 26,737 bytes, 2016.
- No human-written Panorama mod in TypeScript of this size was found.
- The whole git history is from 2026-12-06 on, so any version of `core.ts` or `main.ts` is a `wrong-*` anchor; HEAD as an anchor only proves judges fail obvious slop.

## How to make the judge strict

Ranked by fit to the loop as built:

1. Scripts count what can be counted; the judge rules only on what cannot. The count goes into `Guard:` as must-not-rise. (Hamel Husain: "code-based evals for deterministic failures, and an LLM-as-judge for subjective cases".)
2. A checklist that fails on any fault, each with a file:line and the quoted line, and no overall score. (Hamel: "Just a clear pass or fail decision"; Anthropic: "vague rubrics produce inconsistent judgments".)
3. Checked evidence: the loop's confirming session, with `Capture:` printing line numbers so a citation can be looked up.
4. A subtle `wrong-*` anchor: a cleaned piece with 3 tells planted, so the judge is tested at the level the loop ends at. (arXiv 2607.05904: a hidden-anchor audit caught a pass rate rising from 0.72 to 0.94 while accuracy stayed at 0.20.)
5. A `ref-*` anchor written by people, which catches a judge that is too strict.
6. A person reads a sample of confirmed and rejected claims. (Anthropic: graders "closely calibrated with human experts".)
7. Weak or not possible: an adversarial "manager looking for reasons to withhold" frame ("A reviewer that's asked to find problems will always find something"); telling the judge a piece is known vibe code; a different model per judge (Opus is fixed, and switching models did not fix leniency).

Also: cap at 3 to 5 rounds plus 2 without improvement; do not fix every finding; the judge's 0 cannot prove human authorship (arXiv 2510.10493).

Sources: https://hamel.dev/blog/posts/llm-judge/ , https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents , https://www.anthropic.com/engineering/harness-design-long-running-apps , https://code.claude.com/docs/en/best-practices , arXiv 2502.06193, 2509.01494, 2511.10865.

## Proposed Judged loop section

Mode: judge.

Wanted (proposed wording, to be replaced by the user's own):

    Source code that a GameBanana manager would read as written and understood by a person who reviewed every line. In every file:
    no comment repeats what the line below it says, and comments give the reason, not a description of the code;
    no function, branch, parameter, switch or option exists for a case that cannot happen in this mod or that nobody asked for;
    no small helper, wrapper or constant is used in only one place unless its name says something the inline code would not;
    no two functions do the same job, and no helper redoes what another one already does;
    no failure is hidden: an error is not turned into a default, an empty result or silence when the caller needs to know;
    no null check or fallback guards a value the types or the code just above already guarantee;
    names say what a thing is in today's code and match across files, and no name or comment says which version, rule set or plan step it came from;
    a number with a meaning has a name and at most one line of why, not a paragraph of tuning history;
    the code reads in order, with related code together.
    A fault is major when a reviewer reading the file would point to it as a sign of unreviewed AI output. Name the file and the line numbers and quote the line.

Capture: copies `src/draft/*.ts` into `$LOOP_OUT`, one neutrally named subfolder per module, each file at most 60,000 characters, lines numbered. `scripts/` and tests are left out (they ship nothing and would add about 3 pieces per judge).

Guard: `npm run check`, then the golden replay diff, then a tell-count script that exits 1 when any count is above its baseline.

Anchors: `ref-valve`, `ref-imba`, `wrong-head` (HEAD's `core.ts` in 2 pieces), `wrong-planted` (a cleaned module with a one-use helper, a swallowing catch and a history comment planted), `wrong-offsubject`.

Cost: about $11 a round, `check` about $15 with 5 anchors, the pass confirmation about $11; a 4-round run is about $60 to $80. Stop after 4 rounds or 2 rounds with no keep.

## What the judge cannot establish

Unchanged behaviour (Guard and one in-game match cover it); human authorship; unused exports and duplicates across modules; scripts, tests, README, wiki, commit history and co-author lines; whether the declared AI use matches the code; its own leniency. The user reads `faults.md` and about 10 confirmed and 10 rejected claims after `check` and after `PASS`.

## Where the 27 tells go

- Script count: 2 (comment ratio), 3 (version, "rules N" and plan-tag comments), 4 (version strings against package.json), 5 (probes), 6 and 23 (unused exports and files, knip), 11 (duplicate blocks, jscpd), 13 (numbered names), 21 (test-to-code ratio), 24 (banners, emoji).
- Lint: 7 (no-empty, no-useless-catch), 8 (no-unnecessary-condition; may need oxlint-tsgolint, unverified), 14 (max-lines, max-lines-per-function), 15 (max-depth, max-params), 17 (no-explicit-any, no-non-null-assertion, consistent-type-assertions), 18 (no-inferrable-types), 19 and 25 (greps).
- Judge: 1, 2 (what versus why), 6 (branches that cannot happen), 9, 10, 12, 16, 11 (near-duplicates jscpd misses), 13 (naming drift), 20 (on a sample), 22, 25 (order).
- Outside the loop: 26 (commits), 27 (README prose), 24 ("too uniform", "zero todos": never fixed by adding fake TODOs).
