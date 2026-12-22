# Repo audit: the planner's and researcher's fixed numbers, what enforces them, which tests pin the wording, and forms for moving the judged-loop rules into a skill

Answers: which limits in planner.md and researcher.md are real; which tests pin planner, researcher and judge-loop wording; what judge-loop.py reads from PLAN.md; forms for a planner-side loop skill; cost of uncapped research.

Researcher run of 2026-12-16, 9:38 AM ET. Line numbers are the working tree's.

## Working tree

`plans/human-input-trial.patch` (46,509 bytes) is fully applied and uncommitted: `agents/planner.md` +14 lines (L226-238 pilot, replan steps, References labelling; L241 `Rejected:`/`Accepted:`), `skills/judge-loop/SKILL.md`, `prompts/judge.txt`, `prompts/filter.txt`, `scripts/judge-loop.py`, one line each in `ARCHITECTURE.md` and `CHANGELOG.md`, and untracked `test/quick/judge-loop-person.bats` (9 tests). The weekly-roundup and `ledger.jsonl` changes are unrelated.

## Fixed numbers in agents/planner.md

Real outside limits: L99 and L152 (AskUserQuestion takes 4); L239 cost figures and L222 "3 candidates" (`judge-loop.py:52`, `--max-budget-usd 6 --max-turns 40`). Nothing enforces any other number.

- L50 "at most three groups, because a fourth researcher at once is refused…": false for planners; from 880d276 (2026-11-15).
- L58 later pass "its list is that one fact"; L28 step 4 times research once.
- L64 3 open questions by default.
- L74-77 tier budgets 0–3 calls/2 min, 4–8/5, 6–12/8, plus 6 calls/5 min per question; `researcher.md` L15-17 says "at most 3/8/12", so the files disagree.
- L82 `Answers:` 25 words (the literal prefix is read by `planner-mcp/catalog.py`); L95 2-question extra round; L99 two rounds; L159 3 findings; L174 at most 5; L182-183 refocus triggers; L210 3–5 done-checks; L214 8 Facts bullets.
- L245 "at most 900 words and a requirement at most 40": a hard cap no test or script checks.

## Fixed numbers in agents/researcher.md

None enforced by a tool (no `maxTurns`). L13 3 questions; L15-18 budgets; L20 "A research-depth instruction the planner passes on from the user replaces these budgets."; L32 `--max-time 10`; L35 `timeout 30`; L43/L45 finding 60 words.

## The 3-researcher cap

`hooks/usage-guard/usage_guard.py:34` `MAX_HEADLESS, MAX_SUBAGENTS, DAILY = 2, 3, 30`; block at L497-500; applies only to worker sessions (L16-17, `is_worker` L601-611, L623). The guard log `~/.cache/claude-guard` holds 0 `Agent[researcher]` entries; its 6 "subagents running (max 3)" blocks were worker sessions. Claude Code's limit: at least 20 at once (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`), no session total. `settings.json` sets neither variable.

## Tests that pin wording

No test pins "three groups", "at most", tier names, "read these first", budgets or the 900/40 caps.

- `test/quick/agent-prompts.bats`: :194 `agent-style|agent definition` absent from planner.md and researcher.md; :239 and :257 '`researcher` subagent' plus the Agent tool; :182 the `planner-mcp/server.py` path, `mcp__research-catalog__*`, and no `skills/research-catalog` ("a skill of that name would be listed in every session"); :71 every `skills/…` path an agent names exists; :82 every `~/.claude/skills/…` script is in the repo. Fault: `test/faults/agent-prompts/planner-cannot-delegate.patch`.
- `test/quick/judge-loop-docs.bats`: :66 pins `disable-model-invocation: true`; :78 pins worker.md (`## Judged loop`, script path, `skills/judge-loop/SKILL.md`, "only a pass or the time limit ends"); :86 pins in planner.md `## Judged loop`, `Mode:`, `Wanted:`, `Capture:`, `Guard:`, `Time limit:`, `References:`, `Metric:`, `Direction:`, `Target:`, `judge`, `number`, `cost per round`, `AskUserQuestion`, `verbatim|own words`; :97 no project names.
- Untracked `test/quick/judge-loop-person.bats`: :184 SKILL.md person strings; :217 pins in planner.md `plans/pilot/`, `User said`, `a judged loop follows the eval`, the three labels, `Accepted: <path> | This is it`, both `<path> | <words>` forms, `Skip the pilot`, `what is wrong`, `grep -c '^## '` == 6, steps `1. `/`2. `/`3. `, and none of `verdict|reference picture|pictures a round`.
- Test selection: `feature:judge-loop` has prefix `skills/judge-loop/` (`test/features.txt:31`), so a change to planner.md alone runs agent-prompts only.

## How agents reach skills

Planner frontmatter L4-13: `model: fable`, `effort: low`; tools Read, Glob, Grep, Bash, WebSearch, WebFetch, AskUserQuestion, Skill, Agent, Write, Edit, `mcp__run-agent__*`, `mcp__research-catalog__*`; no `skills:`. Only planner and worker list `Skill`; no agent has `skills:`. Agents reach skills by a script's full path and the SKILL.md path ("read that file first"): `worker.md:47` write-report, `worker.md:52-53` judge-loop.

## What judge-loop.py reads from PLAN.md

The last `## Judged loop` heading (L41, L99) to the next heading; keys `Mode, Wanted, Capture, Guard, Time limit, References, Metric, Direction, Target` (L42); judge mode needs Wanted/Capture/Guard/Time limit, number mode Metric/Target/Guard/Time limit (L124-136); `Rejected:`/`Accepted:` as `<path> | <words>` (L106-111). Planner procedure the script never sees: when to write the section, mode choice, pilot plan and folder, "Skip the pilot", replan steps, labelling questions, the time-limit menu and cost text.

## Worker and evaluator

`agents/worker.md` L50-55 `## Judged loop`: run the script "as `skills/judge-loop/SKILL.md` says (read that file first)". Nothing on a pilot. `agents/evaluator.md` never names the loop; its "User said" record is at L15, L231, L265.

## Other files that repeat these lines

- `wiki/Workflow.md:41` "at most three at once"; :43-44 quotes a step 4 line no longer in planner.md; `wiki/Glossary-and-FAQ.md:70` "Two rounds of four".
- `agents/USAGE.txt:23` "(at most three at once)"; :31-35 the judged-loop paragraph.
- `ARCHITECTURE.md:17` names "the `## Judged loop` passages of `agents/planner.md` and `agents/worker.md`"; :52 the loop decision.
- `agents/README.md:7`.
- `helper-mcp/check-wiki-quotes` checks only blockquotes in `wiki/Workflow.md`.

## docs/agent-style.md rules on numbers

R4 (L14) reason where it is new; R10 (L32) "Named defaults with an escape hatch… keep a fixed format only where it is fragile or a script checks it"; R11; R23 (L73) "A must-always rule goes in a hook"; R24 (L76) "a limit in the frontmatter is enforced and a limit in the prose is asked for"; R26 (L82) "Fixed values get a stated reason"; R36 (L112) "Evaluations first, on every model used"; R41 (L127) "Style limits are defaults with a reason… a fixed cap where a script or a screen enforces it".

## Finding: forms for the loop as a skill

- (A) A planning file in a skill folder, read by path from a 1–2 line trigger in planner.md's `## PLAN.md`; the skill stays hidden; no frontmatter or settings change; `judge-loop-docs.bats:86` and `judge-loop-person.bats:217` point at the new file; `ARCHITECTURE.md:17`, `USAGE.txt:31-35`, `agents/README.md:7`, CHANGELOG updated.
- (B) A separate model-invocable skill called through the Skill tool: its description is listed in every session; hiding it needs `skillOverrides` in `settings.json`, which only the user edits.
- (C) Making `judge-loop` itself model-invocable: reverses `loop-skill-gating.md` choice (6), breaks `judge-loop-docs.bats:66`.
- (D) `skills:` preload: impossible for a hidden skill, undocumented for `--agent`, loads in every planner session.
- (E) A file under `agents/`: would load as an agent.

Recommended: A.

## Finding: earlier practices and reversed decisions

Apply: pointers over copies; say when to load each reference file; one place per rule (R8); R26/R41; R24/R23; "No voodoo constants"; Anthropic's "good heuristics rather than rigid rules". Reversed: `ARCHITECTURE.md:17`; `planner-rules-style-audit.md` G (kept the rules in planner.md); the 2026-11-15 three-groups rule and its copies; L58's one-fact pass. Kept: `loop-skill-gating.md` B(3), "planner.md needs one bullet".

## Finding: smallest change for the research limits

1. L50 → "Give each researcher one part the material splits into (a source, a subsystem, an open question needing its own search), as many as it splits into, because each returns lines on its own part and side-by-side runs finish sooner."
2. L58 → "Another pass: when a finding or an answer opens a question the plan's wording turns on; its list is the new questions, because what is settled stays settled."
3. L28 step 4 adds "and again whenever a finding or answer opens a new question".
4. Drop "at most three at once" in `USAGE.txt:23` and `wiki/Workflow.md:41`; re-stamp the wiki.
5. Optional: L245 becomes "900 words by default… 40 by default".

No test pins these strings. R36 asks for a trial ask on fable.

## Finding: cost of uncapped research

Does not break: the guard never counts planner sessions; Claude Code refuses only past 20 at once. Costs more: tokens (each researcher is Opus at medium effort; about 15× a chat), the planner's context (every reply returns into a fable, effort-low session), session length, over-spawning. Existing soft guards: per-researcher budgets, the reply-line format, Facts' first line (L212). Cheap to add: a scaling sentence; a one-clause reason per extra pass shown in the next round's first question; researchers writing long findings to `plans/research/` and returning paths (needs `Write` in researcher.md); a hard ceiling by `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` in `settings.json` (the user's edit).

Recommended: the scaling sentence plus a Facts line naming each pass, how many researchers and why.
