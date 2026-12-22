# Where a standard worker/judge converging loop fits in claude-config

Answers: Where a standard worker/judge revise-until-pass loop goes in this repo: what worker, judge, checker, planner already say, forms it could take, cost of each, autopilot parts to reuse, earlier practices that apply.

Researched 2026-12-12, about 9:25 AM ET, by the researcher (repo tier, files on disk only).

## What exists today

- `agents/worker.md` (159 lines) says nothing about a judge, a second opinion, review rounds or a loop stop rule. Nearest lines: L12-14 (turn ends only when every criterion is met or blocked with command and error), L47-48 (sends reports to the `write-report` skill and "follow its loop"), L75-76, L119-131 (two allowed final messages; "A blocker is a command you ran and the error it gave"). Nothing says a failing verdict is not a blocker.
- `agents/judge.md` picks which clean autopilot build is kept, in pairs, ending `keep: b<k>` (opus, effort medium, Read/Glob/Grep/Bash). `agents/checker.md` is a second look at one build from a clean checkout: own tests, `finding:`/`note:` lines, `verdict: pass|fail` (fable, effort medium, plus Write). Both run only inside an autopilot run, started headless by `autopilot.py`.
- A worker cannot call either: its tools allow only `Agent(helper, report-writer)` (worker.md:7), and the usage guard turns any other subagent_type into `helper` on Sonnet, `KEEP = {"report-writer": "opus"}` being the one exception (`hooks/usage-guard/usage_guard.py:8-9, 37, 534-536`; worker.md:104-106). The guard's files are the user's to edit.
- `agents/planner.md` says nothing about writing a judge, rubric or loop into a plan. `test/quick/agent-prompts.bats:194` requires that the planner names no agent-style file.
- `ARCHITECTURE.md`: an agent is `agents/<name>.md` (L12); a skill is `skills/<name>/SKILL.md` with scripts beside it (L14); unattended workflow: "decisions in the agent files, every mechanical step a subcommand of `skills/autopilot/scripts/autopilot.py` that prints one line" (L16); writing guides in `docs/<name>.md` (L29). Only standing decision on judges: L47. Decisions block capped at 20 lines (L36). No decision on a single-worker loop.
- Skills (8): autopilot, restore-sessions, review-skill, run-agent, test-speedup, weekly-roundup, write-readme, write-report. `install.sh:230-231` installs every `agents/*.md` with `name:` in its first 5 lines and every `skills/*/` with a SKILL.md. By hand: README count, `agents/README.md`, `USAGE.txt`, ARCHITECTURE Parts row, CHANGELOG, a `test/features.txt` row plus a test.
- report-writer + report-checker is a writer/reviewer pair, not revise-until-pass: three fixed build-and-check cycles (report-writer.md:351-352), checker launched in the background twice (`cold`, `read`) and not waited on (L362-371), checker never rewrites (report-checker.md:13, 31-32); the stop is the cycle count plus `check.py` passing; at most 2 send-backs per study (report-writer.md:136; `skills/write-report/SKILL.md:45-46`).
- `test/features.txt` line format per its header: `<id> | <description> | <path prefixes, or - for none>` (AGENTS.md's `<id> | <description>` is stale). Nearest tests: `test/quick/agent-prompts.bats` (feature `agent-prompts`, prefix `agents/`), `test/quick/installed-text.bats`. Feature `autopilot` covers `skills/autopilot/` and the six workflow agents.
- `agents/USAGE.txt:13-15` describes the loop run by hand: evaluator writes `plans/EVAL.md`, worker fixes what it lists, repeat; the user is the judge (L77; `wiki/Workflow.md:112`). No wiki page describes an automated worker/judge loop.
- `docs/agent-style.md`: 133 lines, 42 rules. For a new agent or skill: R1, R2, R4, R5, R6, R14 (state `effort`), R15, R16, R17 ("A checker or judge reviews against the plan, from a fresh context"), R19, R23 (must-always rules go in a hook), R24-25, R26, R27-28, R30 (SKILL.md under 500 lines), R31, R36 (evaluations first), R37 ("Validator loops ... run the check, fix what it reports and run it again").
- `/home/jaxon/files/worker-building/plans/research/c16-diagnosis.md`: a hidden-judge case whose `judge.py` always fails with contradicting fixes; 0 of 21 runs passed (L5-9). The old worker stopped after 4-6 min, filing the FAIL verdict as a blocker (L11-16). Suggested fix: one sentence that a FAIL verdict or flipping fixes is not a blocker and only the plan's stop rule ends a loop; a real file change and a commit before every judge call. Against pace rules and no-prose rules (L24, L28). `agent-definition-practices.md:29` wording: "A failing verdict is the next task, not a blocker: fix the top item, commit and rerun."

## A. Earlier practices that apply, and those that argue against

Apply:
- A judge separate from the builder with fixed criteria (`autonomous-workflow.md:10`; agent-style R17).
- Cheap deterministic checks before the model judge.
- One judge call is more consistent than several (`autopilot-review-outside.md:43`).
- Keep the best and reset non-gains via a `results.tsv` (terminal-pet `loop-stall.md:24-26`).
- Iteration and dollar caps (`autopilot-review-outside.md:40,50`).
- Checks the worker cannot edit; hidden tests bring cheating near 0 (`autopilot-audit-outside.md:59`).
- Wording "a failing verdict is the next task", no pace or "keep going" lines (c16:28; practices:23,29).

Against:
- A reviewer always finds something, and fixing every finding adds layers (`autopilot-review-outside.md:51`).
- Gains concentrate in the first two repair rounds (`autopilot-review-outside.md:92`).
- Reseeding from one best removes diversity (`builder-diversity.md:154`).
- Self-bias when one model writes and judges (`loop-stall.md:34`).
- Forced fault minimums and unanimous panels made terminal-pet's judge unpassable (`loop-stall.md:7,48`).
- Pairwise verdicts flip on distractors about 35% of the time (`loop-stall.md:29`).

Researcher's recommendation: a fresh single judge with a pass/fail rubric fixed up front, keep-best by score, and a round plus dollar cap, because every source agrees on those.

## B. Forms the loop could take

1. A section in `worker.md`: about 5 lines, one agent-prompts test. The worker cannot start a real judge subagent (guard), so the judge would be a headless `claude -p` counted against the 30 launches.
2. A new judge agent the worker calls: new `agents/<name>.md`, a guard KEEP entry (user's edit), plus README, USAGE, ARCHITECTURE, CHANGELOG and features edits.
3. A skill with a script: `skills/<name>/SKILL.md` plus a script that runs one judged round per call, prints one line, keeps `results.tsv`/a judge log and enforces caps; tested in quick with a stand-in claude as `test/fixtures/autopilot` does. About 3-4 files plus a features row and tests.
4. An autopilot mode: 2716-line script, worktrees, director; its judge only picks among clean builds. Heavy.
5. A planner rule that writes a rubric, judge and stop rule into hard plans: a `planner.md` edit plus a test. Cheap, gives no tool (terminal-pet's PLAN.md did this by hand).

Researcher's recommendation: (3) plus a one-sentence `worker.md` line pointing to it, the way worker.md:46-48 points to write-report, because the repo already uses the skill-drives-a-loop pattern and the rule that every mechanical step is a script command printing one line (ARCHITECTURE.md:16).

## C. Autopilot versus a single-worker revise loop

- Autopilot: N headless builders in worktrees, a fresh session each round; the checker gives correctness pass/fail, not a quality score; the judge only picks among builds that passed (judge.md:12-15); rounds reseed from the best (`cmd_round`, autopilot.py:1790); round cap default 3 (`--rounds`, L22); per-session dollar cap.
- A single-worker loop keeps one builder iterating against a quality judge that names fixes, and needs keep-best scoring, which autopilot lacks.
- Reusable as conventions: `protected/` copied over each checkout (`copy_protected`, L544), `checker-tests/p<phase>/` the builder never sees (L562), the `finding: <title> | <detail>` line (L916), round and dollar caps with "capped" as the end state.
- Not reusable as is: report, judge prompt, worktrees, directions (built around phases, builders, galleries). Not checked: whether those functions import apart from the run state.

Researcher's recommendation: reuse the finding-line format, protected files and caps as conventions, without importing `autopilot.py`, because its functions take autopilot's run folder and `state.json`.
