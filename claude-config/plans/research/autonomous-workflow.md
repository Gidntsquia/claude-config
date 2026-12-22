# Research: an unattended build-check-pick workflow

Three researchers ran 2026-12-05, 7:58–8:09 PM ET, after round 1: Anthropic sources, community GitHub projects, this repo and the user's session logs. Times below are ET.

## Anthropic: harness roles and what failed

- "Effective harnesses for long-running agents": an initializer agent and a coding agent; progress kept in a JSON feature list where an agent may only change `passes` (the model is "less likely to inappropriately change or overwrite JSON files"), a progress file, git commits and a startup routine that reads notes and runs a basic end-to-end test. https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- "Harness design for long-running application development": planner, generator, evaluator; the evaluator drives the running app with Playwright; generator and evaluator agree a "sprint contract" on what done means before building. https://www.anthropic.com/engineering/harness-design-long-running-apps
- What failed: declaring victory early, marking features done early, unit tests or curl missing end-to-end bugs, an evaluator that "talked itself into approving", "Out of the box, Claude is a poor QA agent".
- What made checks trustworthy: a judge separate from the builder, criteria with hard thresholds fixed up front, end-to-end checks in a browser, the full suite run again, pairwise comparison over absolute scores. "Without explicit requirements for comprehensive validation, verification agents take shortcuts" (https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them).
- "Building effective agents": "finding the simplest solution possible, and only increasing complexity when needed"; parallelization by "voting" ("same task several times"); evaluator-optimizer is "particularly effective when we have clear evaluation criteria". https://www.anthropic.com/engineering/building-effective-agents
- Costs seen: harness run 6 h / $200 against solo 20 min / $9; multi-agent about 15x chat tokens, 3–10x a single agent; cost scales linearly with agents. https://www.anthropic.com/engineering/multi-agent-research-system

## Claude Code features for parallel isolated runs

- Worktrees: `claude --worktree <name>` / `-w` makes `.claude/worktrees/<name>/` on branch `worktree-<name>`, from the default branch unless `worktree.baseRef: "head"`; `.worktreeinclude` copies gitignored files; `-p` runs skip the trust check and are never cleaned up automatically. https://code.claude.com/docs/en/worktrees
- Headless `claude -p` works with the normal subscription login; `--bare` needs `ANTHROPIC_API_KEY`. https://code.claude.com/docs/en/headless
- Subagent frontmatter `isolation: worktree`; subagents nest up to three layers (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`). https://code.claude.com/docs/en/sub-agents
- Background sessions `claude --bg` (research preview) stop after about 1 h idle and unattached. Agent teams are experimental, interactive only, not worktree-isolated. Dynamic workflows take "No mid-run user input" and pause at usage limits only in interactive terminals; this install's `settings.json` denies `Workflow`.
- All sessions on a Max login draw from one 5-hour and weekly budget.

## Unattended permissions

- `auto`: a classifier reviews actions; the docs call it the fit for long hands-off tasks and say it "doesn't guarantee safety". Example from the docs: `claude -p ... --permission-mode auto --permission-prompts none`. https://code.claude.com/docs/en/permission-modes
- `bypassPermissions`: "Only use this mode in isolated environments like containers, VMs…"; not used here.
- Sandbox on WSL2 needs `bubblewrap` and `socat`; covers shell commands only. https://code.claude.com/docs/en/sandboxing

## Agent frontmatter

Documented fields: `name`, `description`, `tools`, `disallowedTools`, `model`, `effort`, `permissionMode`, `isolation`, `background`, `maxTurns`, `autoCompactWindow`, `hooks`, `mcpServers`, `skills`, `memory`, `omitClaudeMd`, `initialPrompt`, `color`. `--agent` gives the main thread that agent's tools and model. https://code.claude.com/docs/en/sub-agents

## Picking a winner

- Anthropic: one LLM-judge prompt with a 0–1 score and pass/fail matched humans better than several judges (multi-agent research post). A "Tournament" pattern (N attempts, judged pairwise, because "comparative judgment is more reliable than absolute scoring") is described at https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/ ; that domain was not on the list of official Anthropic domains the researcher was given, so read it as a secondary source.
- Community: CoriChui/bakeoff (rubric, independent judges, ranked shortlist); apiad/aegis issue #477 (a blind pick where the judge sees each diff against the common base plus that candidate's check output); continuous-claude gates on CI. None of the large tools (claude-squad, vibe-kanban, nimbalyst, ruflo) has a built-in judge.

## Community projects

- Session managers where a person picks: vibe-kanban (28,916 stars), claude-squad (8,931), nimbalyst (2,147), ccmanager (1,282).
- Unattended loops: ralph-claude-code (9,745; stops on a completion signal plus an explicit EXIT_SIGNAL, with a no-progress circuit breaker; issues #224 and #340 report false finishes and false trips), continuous-claude (1,386; done phrase 3 times in a row, or max-runs, max-cost, max-duration).
- What recurs in the ones that work: a script or loop holds the steps; each pass starts with a fresh context; done means checks pass, never the agent saying so; a separate judge sees diffs plus check output. Regrets: trusting a done string, prompts of 1,500 words, one long session.
- The user chose "Agent on top, uses the script" knowing this.

## Known failures

- False success from keyword matching (ralph-claude-code #224).
- Runaway spend: a $437 overnight loop that listed one directory 14,000 times; a reported $6,000 loop. The user chose no cap for now.
- Worktree setup: gitignored files such as `.env` missing in a new worktree (vibe-kanban #1947), one database per worktree (#1619), ports.

## Worker count and cost

Community projects use 2–3 (Ying-Kai-Liao/flow PR #193: 2–3; SpillwaveSolutions/parallel-worktrees: 3). Anthropic's material supports 3–5 attempts. Cost is about linear in the count. No project published a measured comparison of counts.

## Screens the user approved

- Every phone-path evaluator run used one screen form: a PNG of 780x1688 px (390 css px at 2x) made by `~/.claude/local-tools/phone-shot.sh plans/phone/NN-slug <url|html|md|text|tmux> <source>`, long pages split into `-pN` parts; the picture enters the chat through a Read call on the PNG (`agents/evaluator.md:132-151`).
- Session 2026-11-18 1:13–1:25 PM ET: four reports, each page with a red bar on top reading "REPORT A - k of n · <slug>"; the user answered "Works" to each. `plans/EVAL_NOTES.md:1-3`: banners were added because "unlabeled cards got mixed up"; terminals are shown as real tmux screenshots.
- Session 2026-11-06 9:07–9:17 PM ET: the one complaint, "I don’t see it. Also, clarify what a “mod” is", came from a screen where the thing to look at was not visible and a term was unexplained; a re-shot single line then got "Works".
- Rules that follow: a labelled banner with page count on every screen, verdict first, one finding per screen, the one place to look, every term explained.

## Repo: what blocks and what can be reused

- Usage guard (`hooks/usage-guard/usage_guard.py:34`): 2 headless runs at once, 3 subagents, 30 launches a day, but it acts only in sessions started as `claude --agent worker` and their subagents (lines 16–17); other agent names pass.
- `settings.json`: `defaultMode` auto; denies `Workflow`, `ScheduleWakeup`, `Agent(evaluator)`, `Agent(planner)`, `Agent(worker)`; a session cannot edit it. Claude Code 2.1.337.
- `agents/worker.md` assumes one worker per project (one `plans/WORKER_NOTES.md`, commits on the current branch, line 107).
- run-agent: `in <dir>` sets a run's folder; no git worktree support; `--next` accepts worker, evaluator, planner, helper (`skills/run-agent/scripts/launch.py:113`); whether `schedule` accepts another agent name was not probed.
- No tool or test in the repo uses `git worktree`.
- Adding an agent or skill: `install.sh:230-231` picks up every `agents/*.md` with a `name:` line and every `skills/*/SKILL.md`; by hand: `README.md:9` ("eight agents, seven skills"), `agents/README.md`, `agents/USAGE.txt`, `ARCHITECTURE.md` Parts table (caps in `test/lib/records.bash:58-66`), `CHANGELOG.md`, `test/features.txt` plus a tagged test. `test/quick/agent-prompts.bats` and `test/quick/installed-text.bats` apply to the new files.
