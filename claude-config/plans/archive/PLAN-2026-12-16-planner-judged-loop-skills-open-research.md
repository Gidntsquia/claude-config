# Spec: Move the planner's judged-loop rules into hidden skills, open up its research (count and rounds), and turn its hard limits into defaults

## Ask
First message: "I want the following:
- Judge loop should be a skill, not baked into the planner definition.
- Research being hard capped at 3 is annoying; some situations call for more researchers at once.
- Also, we should be able to do multiple research rounds sometimes. The hard limits we’ve placed on the model have been more cumbersome than helpful; I want them changed.
- review my latest session logs with the new planner to see where I got annoyed and investigate how to improve
- do online research on the best way to approach these things"

Typed later: "Also, I want the judge loop skill to only be accessible from the planner agent so that it doesn't clog up my context in other sessions"; "The skill for setting up the loop and running the loop are two different things, though they are related".

- Causes from the logs to fix: "Research before options", "Planner decides details", "Fewer confirm rounds", "Plain-words questions", and typed "I like that Anthropic system; let’s do that"; reading confirmed: "Yes, that reading (Recommended)" (researchers sized to the ask; after each round the planner decides whether gaps need another).
- How far the limits change goes: "Defaults with reasons (Recommended)".
- Guard on open research: "Option 3; if it becomes a problem, we can come back to this point" (option 3 was "Nothing extra").
- How the user tells it is right: "I'll just use it".
- How the setup skill is reached: "Hidden skill, read by path (Recommended)".
- Trial rules (pilot first, labelled references), typed: "Those should be skills too; include that in this plan. It’s under the same umbrella of removing things that should be skills from the base planner definition"; reading asked again: "Their own skill".
- First question: "After research is done (Recommended)".

Open: whether the trial's uncommitted script, prompt and test changes are committed with the pilot skill — planner's default: yes, because the pilot skill's `Rejected:`/`Accepted:` lines need them; `plans/human-input-trial.patch` moves to `plans/archive/`.
Open: skill folder names — planner's default: `skills/judge-loop-setup/` and `skills/judge-loop-pilot/`.

## What to build
"I want the following: - Judge loop should be a skill, not baked into the planner definition. - Research being hard capped at 3 is annoying; some situations call for more researchers at once. - Also, we should be able to do multiple research rounds sometimes. The hard limits we’ve placed on the model have been more cumbersome than helpful; I want them changed. - review my latest session logs with the new planner to see where I got annoyed and investigate how to improve - do online research on the best way to approach these things": the planner definition loses what "should be skills", and its research and its limits follow "that Anthropic system", so the user stops typing "research it first".

## Done when
1. `agents/planner.md` holds one judged-loop bullet that names when to read the setup skill; a new session's skill list shows neither new skill (R1–R6).
2. A planner session on an ask with repo and online parts starts as many researchers as the ask has parts, runs a further round when findings leave a gap, and asks its first question after research (R7–R11).
3. `grep -n "at most" agents/planner.md agents/researcher.md` shows only the AskUserQuestion limit of 4 (R12–R14).
4. The same session asks no threshold or value question, and confirms a typed answer only where readings differ materially (R15–R18).
5. Plain `test/run`, `test/run --only judge-loop` and `./install.sh --check` pass (R19–R21).

## Facts
Research ran before round 1 (the folder has files and an EVAL), 3 researchers, and once more during round 1 (1 researcher, on scoping a skill to one agent); tier repo and external.

- Nothing refuses the planner a 4th researcher; the cap is the worker's guard and Claude Code allows at least 20 at once: `plans/research/planner-limits-repo-audit.md`, "The 3-researcher cap".
- Line-by-line list of every fixed number and which are real limits: same file, "Fixed numbers in agents/planner.md" and "…researcher.md".
- Tests that pin wording, and which strings: same file, "Tests that pin wording".
- What `judge-loop.py` reads from the plan, so the section's line names stay: same file, "What judge-loop.py reads from PLAN.md".
- Files that repeat the changed lines: same file, "Other files that repeat these lines".
- No mechanism lists a skill for one agent; `skills:` preload fails under `claude --agent` (probed); a path read is lost at compaction: `plans/research/skill-for-one-agent.md`.
- The 8 causes of annoyance with planner lines and the wording change for each: `plans/research/planner-session-annoyances.md`, "Causes ranked" and "Wording changes per cause".
- Anthropic's scaling rule, round loop and guidance on limits, with quotes: `plans/research/planner-limits-online.md`, Findings 2–4.
- The trial patch is applied and uncommitted: `planner-limits-repo-audit.md`, "Working tree".
- Unverified: plans over 900 words in past sessions (not measured); R13 builds the default either way.

## Requirements
Parts from: "Judge loop should be a skill… Research being hard capped at 3… multiple research rounds… The hard limits… review my latest session logs…"

A. Judge loop as skills: serves done-check 1
1. (user, "Hidden skill, read by path") `skills/judge-loop-setup/SKILL.md`, `disable-model-invocation: true`, holds the committed judged-loop text of planner.md L222-225 and L239-242: modes, the time-limit menu with costs, the section's lines.
2. (user, "Their own skill") `skills/judge-loop-pilot/SKILL.md`, hidden the same way, holds the pilot plan, "Skip the pilot", the replan steps, the labelling questions and the `Rejected:`/`Accepted:` lines (L226-238, L241).
3. (user) planner.md keeps one `## Judged loop` bullet: the two conditions (judged by looking or reading; a fixed number), the path `~/.claude/skills/judge-loop-setup/SKILL.md`, "read it again after a compaction", and "neither holds: no section".
4. (default) The setup skill names the pilot skill's path for judge mode; both files use absolute `~/.claude/skills/…` paths and say in their description that only the planner reads them.
5. (user, "two different things") `skills/judge-loop/` stays the worker's run skill; `agents/worker.md` is unchanged.
6. (default) The moved text is written as defaults with one-clause reasons (agent-style R26, R41); every string `judge-loop.py` reads is unchanged.

B. More researchers at once: serves done-check 2
7. (user, "that Anthropic system") L50 becomes: one researcher per part the material splits into; one for a lookup, 2–4 for a comparison, more for an open investigation; Claude Code's 20 at once is the only ceiling.
8. (user, "Research before options") Step 4 and "When research runs": repo and online research go out side by side before round 1 whenever the first message names something to look up, empty folder included (assumed).

C. Research rounds and limits: serves done-checks 2 and 3
9. (user) After each round the planner lists the gaps that would change a requirement or an option and sends a round for those; it stops when a round settles nothing new. L58's "that one fact" goes.
10. (user, "After research is done") Round 1 is asked once every option rests on a finding; each research round gets one line of text saying what went out.
11. (user, "Nothing extra") No round cap, no stop question and no budget shown to the model is added.
12. (user, "Defaults with reasons") Every number in planner.md and researcher.md the audit lists as unenforced reads as a default with its reason and a way out; "at most" stays only for AskUserQuestion's 4.
13. (default) L245 reads "900 words by default" and "40 by default"; researcher.md L15-17 budgets match planner.md L74-77 as ranges.
14. (default) researcher.md: a researcher that stops with questions unanswered names each and why, so the planner can send another round.

D. Causes from the session logs: serves done-check 4
15. (user, "Planner decides details") Approach, threshold and value choices research can rank are the planner's, stated as defaults in the plan; questions cover goals, taste and what would convince the user. L160 is reworded to match.
16. (user, "Fewer confirm rounds") L119-125: a typed answer gets a confirm question only when its readings lead to materially different work; otherwise the direct reading goes into the plan as assumed.
17. (user, "Fewer confirm rounds") Refocus is skipped when the first message names one purpose and the direction did not change, and never follows a typed purpose answer.
18. (user, "Plain-words questions") A question uses no internal term without a plain explanation beside it.

E. Tests and records: serves done-check 5
19. (default) Tests first: `judge-loop-docs.bats:86` and `judge-loop-person.bats:217` check the two skill files; a new test checks planner.md names the setup path and lacks the moved strings; `test/features.txt` gains both folders' prefixes.
20. (default) `agents/USAGE.txt:23,31-35`, `wiki/Workflow.md:41,43-44`, `ARCHITECTURE.md:17`, `agents/README.md:7` and `CHANGELOG.md` say the new state; `helper-mcp/stamp-wiki` and `check-wiki-quotes` run; the wiki is committed.
21. (default, see Open) The trial's script, prompt and test changes are committed with the skills; the patch file moves to `plans/archive/`.

## Constraints
Markdown agent files, bash and Python as the repo has them; bats tests through `test/run`; `docs/agent-style.md` for all agent text; `settings.json` is not edited; planner.md and researcher.md name no agent-style file.

## Acceptance criteria
- [ ] Done 1 / R1–R6: `grep -c "pilot" agents/planner.md` is 0; both SKILL.md files exist with `disable-model-invocation: true`; a fresh `claude` session's skill list names neither.
- [ ] Done 2 / R7–R11: `grep -n "three groups\|fourth researcher\|that one fact" agents/planner.md` prints nothing; the new lines read as R7–R10 say.
- [ ] Done 3 / R12–R14: the `grep "at most"` of done-check 3; researcher.md and planner.md budgets agree.
- [ ] Done 4 / R15–R18: read L119-125, L160 and the Refocus section against R15–R18.
- [ ] Done 5 / R19–R21: `test/run`, `test/run --only judge-loop`, `./install.sh --check` and `check-wiki-quotes` output; `git status` shows no trial file uncommitted.

## Amendments
- 2026-12-16 "Make sure this was written with agent definition best practices"
  - [ ] Every line this plan added or changed in `agents/planner.md`, `agents/researcher.md`, `skills/judge-loop-setup/SKILL.md` and `skills/judge-loop-pilot/SKILL.md` follows `docs/agent-style.md` and Anthropic's published guidance on writing agent and skill prompts; WORKER_NOTES.md lists each rule or guideline checked, with the lines it touched and what changed. (user)
- 2026-12-16 "I want it pushed--send to worker to do that"
  - [ ] `main` (with this plan's commits) and the `wiki/` repo are pushed to their remotes; `git status -sb` shows no "ahead" in either.
