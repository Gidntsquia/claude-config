# claude-config ⚙️

<p align="center">
  <img alt="The status line showing the project name, git branch, model, and 5-hour usage" src="https://raw.githubusercontent.com/wiki/Gidntsquia/claude-config/statusline.png">
</p>

My [Claude Code](https://claude.com/claude-code) setup: thirteen agents, twelve skills, a custom status line, and my global `CLAUDE.md` and `settings.json`. The files live in this repo and `~/.claude` holds symlinks to them, so edits made from either place end up here.

The agents split a project into planning, building and checking. The [wiki](https://github.com/Gidntsquia/claude-config/wiki) is a beginner's guide to that workflow, starting from a fresh Windows or Mac install.

## Quickstart 🚀

Requires Claude Code. Paste this sentence into it:

```
Install https://github.com/Gidntsquia/claude-config following its INSTALL.md
```

Claude asks four questions (projects folder, terminal setup, status line, settings) and keeps your existing settings, agents and CLAUDE.md unless you say otherwise. When it's done it gives a short tour.

To install without Claude, you need git, bash and python3:

```
git clone https://github.com/Gidntsquia/claude-config ~/.claude-config
cd ~/.claude-config
./install.sh --projects ~/files --terminal --statusline squid --settings merge   # Installs the choices you pass
./install.sh --check   # Prints one PASS/FAIL line per item
```

`./install.sh --help` lists every flag. Your choices are saved in `~/.claude/claude-config.json`, so a later `./install.sh` with no flags applies them again.

IMPORTANT: never add `.credentials.json`, `history.jsonl`, `projects/`, or any other session data to the repo.

Other commands, run from a project root:

```
claude --agent planner            # Turns what you ask for into plans/PLAN.md
claude --agent worker             # Builds what PLAN.md specifies
claude --agent evaluator "."        # Shows the result as cards (pictures in the chat: phone mode, the default), asks what happens next, ships on your word
claude --agent evaluator "desktop"  # The same at the desk: the cards also open as one page beside your terminal
claude --agent helper             # Guides a beginner through the planner, worker and evaluator
claude --agent director           # Unattended: asks until the criteria are checkable, then builds and checks alone; you approve the merge
```

To update, tell Claude: "update my claude-config to the latest release, following https://github.com/Gidntsquia/claude-config/blob/main/UPDATING.md". The steps keep your own edits and relink everything.

## Features 🔬

- The planner asks a few questions and writes a spec with the requirements and acceptance criteria. When a requirement rests on a fact it can't know, researcher subagents look it up.
- The worker builds the spec and follows what you tell it over what the plan says. At the usage limit it writes down what's done and hands off to a fresh worker.
- The evaluator shows what was built as cards, then asks one question: ship it, back to the worker, back to the planner, or show more. Whatever you type is the verdict. On "ship" it commits and pushes in that session. Small changes you ask for are added to the spec, and big ones are sent back to the planner.
- Every agent ends with the `/run-agent` line that starts the next one in the same tmux pane. Add a time like `in 2h` or `after window` to schedule the run.
- The evaluator runs in phone mode by default: each card arrives as a picture in the chat, so you can check the work away from the desktop, and nothing opens there unless you ask to be shown a card. `evaluator "desktop"` also opens the cards as one page beside your terminal.
- Before a worker hands off, a fresh read-only checker (`plan-checker`) tries every check of the plan against the build; the worker fixes what it finds, has those lines checked once more, and opens its notes with what is still unmet. The evaluator's first card shows that.
- usage-guard stops a worker before it starts more than 2 headless `claude` runs or 3 subagents at once. A launch past 30 a day in a project, or past the worker's own launch plan, is refused with the `guard allow` line you can run. While the status line's reading of your real usage is under 10 minutes old, the percentages replace the 30 a day: a warning from 80% of the 5-hour window or 90% of the week, and no new launch from 95% of either. A refusal ends that one call: the worker goes on with the rest, and nothing asks Yes/No.
- The director starts an unattended run. It asks through menus until every success criterion is a command or a screen capture, splits the work into phases and asks for two caps (dollars a session, rounds a phase). An orchestrator then runs 3 builders in parallel git worktrees, one phase at a time, each by a direction of its own that one session writes at the start of the phase: a fresh checker on another model tests each build from a clean checkout, its findings go back to the builders until a build is clean, a judge keeps one, and every builder starts the next phase from it. When you come back the evaluator is waiting in the pane: it opens a gallery of the app's real outputs and a report of at most 16 phone screens about the app, each opening with its answer in one sentence, with the directions tried in each phase and the run's cost and time, and merges the kept build into main only when you say yes.
- The helper asks where you are in the workflow, then helps one step at a time. It answers only from the agent files, the wiki and the Claude Code docs.
- The assistant runs your tmux sessions from one chat. It reports where each project is, starts agents in free panes and schedules runs.
- `/restore-sessions` reopens the Claude Code sessions a restart killed, and `write-readme` writes a README like this one.
- With `--terminal`, new terminal tabs open tmux with 4 panes in your projects folder. `statusline.sh` draws the status line with a different color for each model.

## Documentation 📚

More details in the
[wiki](https://github.com/Gidntsquia/claude-config/wiki):

- [Wiki home](https://github.com/Gidntsquia/claude-config/wiki) — where to start
- [Setting Up WSL](https://github.com/Gidntsquia/claude-config/wiki/Setting-Up-WSL) — Windows first-time setup
- [Setting Up Claude Code](https://github.com/Gidntsquia/claude-config/wiki/Setting-Up-Claude-Code) — install, sign in, first run
- [Install This Config Repo](https://github.com/Gidntsquia/claude-config/wiki/Install-This-Config-Repo) — the install, step by step
- [Getting Started](https://github.com/Gidntsquia/claude-config/wiki/Getting-Started) — a first project step by step
- [Workflow](https://github.com/Gidntsquia/claude-config/wiki/Workflow) — what each agent does
- [When the Worker Is Blocked or Waiting](https://github.com/Gidntsquia/claude-config/wiki/When-The-Worker-Is-Blocked-Or-Waiting) — refused commands, long waits, the usage limit
- [How the Evaluator Opens Items](https://github.com/Gidntsquia/claude-config/wiki/How-The-Evaluator-Opens-Items) — hidden windows and file pages
- [Cheat Sheet](https://github.com/Gidntsquia/claude-config/wiki/Cheat-Sheet) — commands and common pitfalls
- [Glossary and FAQ](https://github.com/Gidntsquia/claude-config/wiki/Glossary-and-FAQ) — terms and beginner questions
- [The Golden Context Window](https://github.com/Gidntsquia/claude-config/wiki/The-Golden-Context-Window) — `/compact`, `/clear` and the cache
- [Features](https://github.com/Gidntsquia/claude-config/wiki/Features) — every agent, skill and option
- [Updating](https://github.com/Gidntsquia/claude-config/wiki/Updating) — what an update does with your edits
- [Context Trimming](https://github.com/Gidntsquia/claude-config/wiki/Context-Trimming) — settings that shrink every session's context
- [Release 1.3 Details](https://github.com/Gidntsquia/claude-config/wiki/Release-1.3-Details) — the full 1.3 change list
- [Fewer login prompts](docs/login.md) — why Claude Code asks to log in again, and every way to stop it
- [AI Tells](docs/ai-tells.md) — writing habits that read as AI
- [Agent style](docs/agent-style.md) — how the agent files are written
- [Report style](docs/report-style.md) — how a run's report and the evaluator's questions are worded

`examples/first-project/` is the finished app from Getting Started, and `agents/USAGE.txt` has the hand-off rules between agents.

## License 📄

[MIT](LICENSE).
