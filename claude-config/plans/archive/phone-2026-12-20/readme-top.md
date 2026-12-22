# claude-config ⚙️

<p align="center">
  <img alt="The status line showing the project name, git branch, model, and 5-hour usage" src="https://raw.githubusercontent.com/wiki/Gidntsquia/claude-config/statusline.png">
</p>

My [Claude Code](https://claude.com/claude-code) setup: five agents, six skills, a custom status line, and my global `CLAUDE.md` and `settings.json`. The files live in this repo and `~/.claude` holds symlinks to them, so edits made from either place end up here.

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

`./install.sh --help` lists every flag. Your choices are saved in `~/.claude/claude-config.json`, so a later `./install.sh` with no flags applies them again. A file it replaces is kept as `<name>.pre-link`. If you already have an agent or skill with one of this repo's names, it stops and asks (`--agent-clash keep|replace|skip`).

IMPORTANT: never add `.credentials.json`, `history.jsonl`, `projects/`, or any other session data. `~/.claude/skills/synced` is managed by Claude and stays out of the repo.

Run the agents from a project root:

```
claude --agent planner     # Turns what you ask for into plans/PLAN.md
claude --agent worker      # Builds what PLAN.md specifies
claude --agent evaluator "."      # Launches the result, asks you if it works, writes plans/EVAL.md
claude --agent evaluator "phone"  # Same when you follow on your phone: pictures in the chat, no windows
claude --agent helper      # Guides a beginner through the planner, worker and evaluator
claude --agent report-writer   # The essay a study's data supports, in a storyteller's voice: your ask quoted first, one moment of the study as a scene, the "But", then the answer, every figure a sourced {key}; a report-checker subagent reads it once in the background. Opus medium. When and how to call it: skills/write-report/SKILL.md
claude --agent report-checker  # Second set of eyes on a report (the writer runs it itself); Opus medium
```

Other commands:

```
./install.sh --statusline plane              # Plane mascot and easter eggs in the status line
bash ~/.claude/statusline.sh --preview plane # Shows every plane easter egg
```

To update, tell Claude: "update my claude-config to the latest release, following https://github.com/Gidntsquia/claude-config/blob/main/UPDATING.md". The steps keep your own edits and relink everything.

