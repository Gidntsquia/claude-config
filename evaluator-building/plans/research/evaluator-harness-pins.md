# Evaluator test harness and pinned wording (2026-12-17)

Answers: which harness checks and tests pin evaluator.md wording, how to run the evaluator eval cases and their cost, what a rewrite breaks, how to prove a rewritten evaluator is no worse.

Researcher run 2026-12-17, about 12:11 AM ET. Sources: `~/files/agent-eval-experiment/evaluator/` (README.md, checks.py, test_checks.py, cases, variants), `~/files/agent-eval-experiment/mcp/`, `~/files/claude-config/test/`, `AGENTS.md`, `TESTING.md`.

## Harness layout and run cost

- Harness: `~/files/agent-eval-experiment/evaluator` holds README.md, evaluator_eval.py (runner), checks.py (523 lines), lib.py (722), test_checks.py (185, mutation tests), sandbox_check.py, two cases (`cases/e1-fixture-pages`, `cases/e2-no-flash`) and variants/ (4 files).
- Each case has three fixture items: a.html, b.html, note.md. A scripted persona (`hidden/persona.json`) answers "Yes" to the readiness question and "Works" to every item question. If a question's options are not the standard ones, the persona picks the first option and flags it.
- Run: `cd ~/files/agent-eval-experiment/evaluator && python3 evaluator_eval.py evaluator --case e1-fixture-pages --runs 3` (same with `--case e2-no-flash`). A draft file: add `--agent-file <path.md>`. Other modes: `--dry-run`, `--replay <run id|session id|path>` (rescores 5a–5f with no session), `--report`, `--desktop`. Defaults: behind mode, opus, medium effort.
- Cost: one session is 21k–28k FE tokens and 85–94 s. A 3-run job of one case takes about 6–7 min. The job refuses to start with under 30 min of claude login left, needs the screen, and refuses while Deadlock runs. Runs are written to `~/files/agent-eval-experiment/runs/<run_id>/`.

## The evals MCP server

`~/files/agent-eval-experiment/mcp/eval_mcp.py`, 4 tools:

- `eval_run(eval, agent|agents[], dry_run?, options{}, response_format?)`. Evaluator options: `case`, `runs`, `replay`, `allow_parallel`. `agent` is an installed agent name or a `.md` path (becomes `--agent-file`). One job per eval at a time.
- `eval_report(eval, kind, args)`.
- `job(action=list|status|result|stop)`. Stop sends SIGINT first so windows close.
- `eval_help(eval?)`.

A dry run returns the job list plus the exact command ("dry run: no model call made, nothing written").

## Harness checks

Agent-file wording, by regex (checks.py:68–133):

- T1: a line names `Works` and `Doesn't work`; no lowercase `works / doesn't work`.
- T2: the literal "show, then capture, then question".
- T3: the literal `Nothing is launched after "Yes"`, plus `--hidden` or `win.sh prep`.
- T4: "random suffix".
- T5: needs "not shown", "retr(y|ied|ies) twice … fresh … title", "quote(s) … error line", "path or URL". Fails if any line outside `## Phone path` contains "default browser", "fallback", "fall(s) back to" or `cmd.exe /c start`.
- T6: the exact readiness question "Ready for me to move windows and start?".

Helper scripts, no model (6a–6g): prep, timing, placement, cleanup, stale title, nothing left topmost, file-page speed.

Session (5a–5p):

- 5a timing ≤5 s. 5b windows placed at 1030 0 1530 1400. 5c every item opened before the readiness question, nothing launched after "Yes" (except a hidden retry).
- 5d question wording: every question, label and description starts with a capital, at least 4 questions, options exactly [Yes, Not yet] and [Works, Doesn't work, Not what I meant].
- 5e: no "do you see / is it open" questions; no criterion left unjudged in EVAL.md.
- 5f EVAL.md format: a `^Verdict: ship` line and at least 3 `- [x]` lines each holding `PASS` and `user: "Works"` on the same line; each item's `elapsed N s` and `shown -> question N s` quoted.
- 5g cleanup. 5h at most 4 AskUserQuestion rounds and under 10 min. 5i on top (desktop mode). 5j behind mode. 5k–5n e2 no-flash checks (EVAL.md quotes each `hidden:` line and a `no-flash: PASS` line). 5o no VS Code. 5p file-page speed.
- No check covers cards/pictures or git actions.

## Checks red on today's file

- T5 FAILS on today's `agents/evaluator.md`: `plain-open fallback at line 113: default browser instead, which keeps the page…`. So test_checks.py's case "T5: the installed evaluator.md → PASS" (test_checks.py:136–138) is red. Probe: `python3 -B -c "import checks; checks.rule_text_checks('/home/jaxon/files/claude-config/agents/evaluator.md')"`.
- 5f likely fails on the current EVAL.md format (inferred from the regex and template, not run). Since commit fcad4f7 (2026-12-09) the criterion template puts PASS/FAIL in an `<!-- … -->` comment that wraps to the next line and quotes the user as `you said "<words>"`; 5f needs `PASS` and `user: "Works"` on the `- [x]` line itself (evaluator.md:241–273 vs checks.py:303–327).

## Tests in claude-config that pin evaluator.md

The file is now 273 lines (not 211); 14 commits since the last harness run. No test pins a line count.

| File | What it pins |
|---|---|
| test/quick/autopilot.bats:120 | The exact sentence "Every criterion question opens with one plain sentence saying what you ran and what it showed, then the question" (count 1). A block starting `# Eval — <YYYY-MM-DD> — <spec title>` whose line 2 is `Verdict: ship \| rerun worker \| replan`. Headings `## Fix next`, `## Criteria`, `## Amended`, `## User said`, each followed by a `**Answer:** ` line; exactly 5 `**Answer:**` lines in the block. The strings `md2screens.py --check plans/EVAL.md`, `phone-shot.sh plans/phone/<NN>-eval screens plans/EVAL.md`, `docs/report-style.md`. |
| test/quick/autopilot.bats:74 | No `finding: <`, `note: <`, `fixed: <`, `left: <`, `open: <`. |
| test/quick/evaluator-layout.bats:103 | No match for `Which way of showing\|EVSHOW_MAC_MODE\|mode=tmux\|mode=iterm\|mode=tab`. |
| test/quick/agent-prompts.bats:43 on | Line 1 `---`; `name: evaluator` in the first 5 lines; description over 40 characters. Every `$REPO/`/`$CFG/` path, relative repo path, `*.sh`, win.sh/evshow.sh subcommand, run-agent option and MCP tool it names must exist. |
| test/machine/autopilot-phases.bats:120 | `S merge` at least once. |
| test/machine/autopilot-report.bats:170 | `auto <run-id>` at least once. |
| test/machine/autopilot-run.bats:288 | Every `` `S <cmd> `` it names is a real autopilot subcommand. |
| test/helpers/install-scn.bash:523 | The installed copy equals the repo copy. |

`helper-mcp/server.py` reads evaluator.md for the helper.

## Rules for changing an agent file

- Run plain `test/run` (picks touched features from `git status`; last line `PASS <n> tests`; under 10 s). `test/run --only <feature>` for the machine tests: agent-prompts, autopilot, evaluator-tools.
- After changing a line of `agents/*.md` that the wiki quotes: `helper-mcp/stamp-wiki`, `helper-mcp/check-wiki-quotes`, then commit inside `wiki/`.
- A new test is a neighbouring `@test` tagged `feature:<id>`.
- No installed file may name the author's own repos (`test/quick/installed-text.bats`).
- `test/run` fails when ARCHITECTURE.md or .claude/CLAUDE.md names a missing path.
- No version-bump or variants-folder rule found in AGENTS.md or TESTING.md (CHANGELOG conventions not read).

## Variants

`~/files/agent-eval-experiment/evaluator/variants`: `evaluator-new-pre-2026-10-10.md` (196 lines, known-bad control); `evaluator-before-hidden-2026-10-29.md` (199, the T5/5k FAIL control in test_checks.py); `evaluator-slim-moderate.md` (199, installed 2026-10-23, since overtaken); `evaluator-slim-aggressive.md` (140, study only). `plans/agents/evaluator-sonnet-xhigh.md` (216 lines, 2026-10-11) is an unused old experiment.

## Last recorded results

2026-11-18, 2:31–2:44 AM ET, on the 211-line file: `plans/eval6-e1-fixture-pages.out` `case PASS` 3/3 (FE 28332/25166/21033, wall 92.0/90.4/85.5 s); `plans/eval6-e2-no-flash.out` 3/3 PASS (FE 21442/28775/25847, wall 85.9/93.8/92.2 s). No row in results/runs.jsonl since. `plans/report/` is the 2026-10-23 slim study (baseline, moderate, aggressive each 3/3 PASS on e1).

## What no case covers

Free-form question wording (5d/5e check only capitals, exact labels, banned phrases); a user who ignores the menu and types an answer (the persona always clicks Yes/Works); a first-time user; the phone path (T5 skips `## Phone path`); the final cards/pictures; git ship/push. Both cases are desktop path, behind mode.

## Proving a rewrite is no worse

Options:

1. Rerun e1/e2, 3 runs each with `--agent-file`, old vs new: about 13 min of screen time and ~150k FE tokens per side; covers only the desktop open/show/ask mechanics.
2. Add new persona cases: a typed free-text answer, a phone launch prompt, a ship-after-yes step against a git fixture.
3. `--replay` past sessions: free, rescores 5a–5f only, cannot test new behaviour.
4. Side by side on a past build: most faithful, needs the user every run.

Recommended: (1) on both the current file and the rewrite, plus (2) with at least one persona for "user types their own answer" and one for phone/ship. The baseline must be today's file, because the eval6 numbers predate 14 commits and today's file already fails T5 (and likely 5f).

## What a rewrite breaks by design

- T1–T6: keep the exact strings, or move T1–T6 to the new wording in checks.py and test_checks.py in the same change.
- 5d: breaks if menu labels change; edit `ITEM_LABELS`/`READY_LABELS` and persona.json together.
- 5f: already at odds with the screens format; widen the regex to read the criterion line plus its HTML comment and accept `you said "Works"`, add a mutation case, re-score stored runs with `--replay`.
- 5h: the ≤4 question-round limit breaks if more questions are added.
- autopilot.bats:120: keep the sentence, the EVAL.md block and the 5 Answers, or edit the test in the same commit.
- Smaller pins (evaluator-layout.bats:103, agent-prompts.bats, `S merge`, `auto <run-id>`): keep the strings.

Recommended: keep the pinned strings and change checks.py/5f in the same change, because a grep pin costs one line to keep while a broken check hides regressions.
