<!-- Last synced: 2026-11-18 | planner=f151b403341e, worker=d4497544e3ec, evaluator=b8724e8db5d6, USAGE=2a9c65f11940 -->
# The workflow: planner, worker, evaluator

Three agents (Claude Code sessions with a fixed set of instructions) run one after another from your project folder. They never talk to each other directly; each one reads and writes files in a folder called `plans/`, which git ignores on purpose. You start each one yourself, in a fresh session, with one command.

```
claude --agent planner "<your idea in a sentence>"      writes plans/PLAN.md (the spec: what to build)
claude --agent worker "."                                builds it, writes plans/WORKER_NOTES.md
claude --agent evaluator "."                             writes plans/EVAL.md (ship / rerun worker / replan)
claude --agent evaluator "phone"                         the same eval when you follow on your phone: pictures in the chat
claude --agent worker "."                                when EVAL.md says "rerun worker"
claude --agent planner "Replan based on plans/EVAL.md"   when EVAL.md says "replan"
```

Inside tmux the same steps run as `/run-agent` lines typed into the session that has finished. Each one replaces that pane's session with the next agent, so there is no `/exit` and nothing to retype:

```
/run-agent worker "."
/run-agent evaluator "."
/run-agent worker "." in 2h      # scheduled: /run-agent jobs lists it, /run-agent cancel drops it
```

Every agent ends with its next step as three lines you can copy. The worker's last message, for example:

```
Next, check this work with the evaluator here:
/run-agent evaluator "."
Without run-agent: claude --agent evaluator "."
```

The first line says when to run it, the second is the `/run-agent` line for a tmux pane, and the third is the plain command for any other terminal. The agent name shows as `@planner`, `@worker` or `@evaluator` in the header so you can tell which one is running. If you want help while they run, keep `claude --agent helper` open in a second terminal.

The quoted lines below are copied from each agent's own file in `agents/`. The stamp at the top of this page records which versions they were copied from; the helper's `workflow_status` tool compares it with the live files and says "stale" when they drift.

## The planner (`agents/planner.md`)

**What it does.** You give it an idea in a sentence. It asks menu questions, four at a time, usually two rounds, and turns your answers into a spec. Picking the recommended option is always fine for a first project.

> You turn a short app idea into `plans/PLAN.md`, a spec a worker builds from. The fastest way to find the picture in the user's head is to show
> them concrete options and let them pick and correct, so you ask through menus.

**Research.** When a requirement rests on a fact the planner can't know (an API's limits, a file format, what a library supports), it hands a list of questions to the `researcher` subagent, at most three at once, and waits for their findings:

> 4. Research, once, through the `researcher` subagent (Agent tool); you never look facts up
>    yourself beyond step 1's read.

Each finding longer than a line goes under its own heading in `plans/research/<slug>.md`, and the spec's Facts section points at it in one sentence, so the worker can open the detail when it needs it.

**What it writes.** `plans/PLAN.md` (and `plans/` into `.gitignore`), plus `plans/research/` when it researched. Old plans go to `plans/archive/`.

> PLAN.md: `# Spec: <one line>`; `## Ask` (the idea and the user's answers, verbatim); `## What

**What it never does.** It writes no code and changes no file outside `plans/` and `.gitignore`:

> output is the plan. The only files you create or change are `plans/PLAN.md`, files under `plans/research/` and `.gitignore`,

**How it ends.** One line naming the file, then the three next-step lines for the worker:

```
Next, once the plan looks right, start the worker here:
/run-agent worker "."
Without run-agent: CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1 claude --agent worker "."
```

The settings before `claude` in the last line keep the worker's subagents on Sonnet, three at a time; `/run-agent` adds them for you.

## The worker (`agents/worker.md`)

**What it does.** Builds what the spec says. It decides *how*; the spec says *what*. It takes several minutes, often longer; that is normal.

> Build what `plans/PLAN.md` specifies. How is your call; the spec says what. Its `## Amendments`
> section, if present, is part of the spec and wins over the text it replaces. If `plans/EVAL.md`
> exists, fix what it lists first. Read `AGENTS.md` and `CLAUDE.md` before starting. Start: if
> `plans/WORKER_NOTES.md` ends with a `## Stopped at usage limit` section, read it first and begin with
> its Next line (the section stays in the file as history).

**You outrank the plan.** Anything you type to it while it works comes first:

> The user, then the spec, then your own plan of work. Whatever the user says in this session wins
> over everything written down. A problem they report is the next thing you fix; an instruction they
> give is done now and checked.

**What it writes.** Your project's code, commits as it goes, and a short notes file:

> - `plans/WORKER_NOTES.md`, a few lines: each acceptance criterion, met or not, and what you
>   observed; how to launch the project so the evaluator can show it.

**Blockers.** A step counts as blocked only with the command it ran and the error it got. When a permission prompt or the auto-mode classifier refuses a command, the worker writes the command and the reason under `## Denied` in `plans/WORKER_NOTES.md`, tries at least two other ways to reach the same result, and builds everything that does not depend on it before it reports the step as blocked.

**usage-guard.** A hook counts the worker's expensive launches: at most 2 headless `claude` runs at once, 3 subagents at once and 30 launches a day per project. After each launch the worker sees a line like `usage-guard: 5/30 used today, 25 left`, and a blocked launch ends with the smaller command to run in its place. You check or lift the limit with `guard status`, `guard allow 2h` and `guard usage`.

**When only waiting is left.** If every open criterion needs time (a long run, a scrape), the worker schedules its own relaunch for when the result can first be read, appends a `## Waiting` section to `plans/WORKER_NOTES.md` (its heading carries the time in ET) saying what is running and when the relaunch fires, and ends with the `scheduled #N: ...` line run-agent printed. The relaunched worker reads that section first.

**At the usage limit.** When your plan's usage runs out mid-task, the worker writes `Done:`, `In progress:` and `Next:` and pipes them to `run-agent.sh --handoff`. That adds a `## Stopped at usage limit` section to the notes and schedules a fresh worker for when the window resets; its last message is at most six lines with the three lines the script printed.

**What it never does.**

> - Do not edit `plans/PLAN.md` or `plans/EVAL.md`. Lasting repo facts go in `AGENTS.md`.

It does not ask you for permission to do plan work, and its last message never ends on a question or an offer: `Permission questions about plan work are
forbidden: the plan is assumed correct`.

**How it ends.** Its last message says what is met (and lists anything not done with the command and error), then the three next-step lines for the evaluator:

```
Next, check this work with the evaluator here:
/run-agent evaluator "."
Without run-agent: claude --agent evaluator "."
```

## The evaluator (`agents/evaluator.md`)

**What it does.** Opens the result next to its question and asks you whether it works. You judge by looking. It will move windows around; that is expected.

> Answer one question: does the work do what the user wanted? The user judges. Put each thing in front of them already open, in the
> right state, one at a time, and ask questions they answer by looking. Anything beyond looking is too much. Never edit source.

**Hidden opens, then one question per item.** On the desktop the evaluator opens every item before it asks anything, each one hidden off-screen. Then it asks once:

> Then ask one AskUserQuestion: "Ready for me to move windows and start?",
>    options "Yes" / "Not yet" (on "Not yet" the watcher keeps waiting).

After you answer, `evshow.sh` brings the first item on screen and its question follows within a few seconds. Each item gets one question, and the next item is shown only after you answer. With `evaluator "phone"` nothing opens on the desktop: each item comes as a picture in the chat.

**Nothing shows before its question.** Every item is opened through `win-app.sh --hidden` (or `term-open.sh` for a terminal): a WinEvent hook catches the new window at creation and moves it off-screen with no taskbar button before its first paint, and `win.sh show` brings it on screen only when the question is up. `flash-test.sh <firefox|wt> 20` launches an app 20 times under a ~35 fps screen capture and counts frames in which anything flashed. Measured 2026-10-29: firefox `frames: 0 over 20 launches, max hide 16 ms`; wt `frames: 0 over 20 launches, max hide 16 ms`. So no app needed the fallback of opening as a tab in your own window. The "taskbar frames" the tool also prints for wt are the active-button highlight of whatever window had focus as it fades; no new button appears.

**Files are shown as pages in Firefox; VS Code is never opened.** A `.md`, log, text or source file is turned into one self-contained HTML page by `file-page.sh "<path>" [A-B]` and opened in Firefox like any other item. A `.md` is rendered (headings, lists, tables, code blocks, links, images; relative links and images resolve against the file's folder); any other file is plain monospace text with line numbers, and `A-B` shows only those lines under their real numbers. Every page starts with the file's absolute path and its modified time in ET; a file over 2 MB shows its last 5,000 lines under `showing last 5000 of <N> lines`. The helper prints one of two lines:

- `page: <html path>|<title>`: the page was written under the session's state dir; the title is `<file name> fp-<6 random characters>`, and the evaluator opens it with `win-app.sh --hidden --title "<title>" firefox "<html path>"`.
- `not built: <reason>` (exit 1): nothing was written.

The page is a snapshot: it is built anew for every open. A `.md` that exists on GitHub still opens as its GitHub URL.

**When an item does not open.** Every failed open prints one line that names its cause, and the evaluator retries twice with a fresh title. If the third open fails too it opens nothing else: it quotes the line in that item's question together with the item's path or URL, and goes on to the next item. While a full-screen game runs it retries nothing and gives you the path with the game line.

| Line | Exit | Meaning |
|---|---|---|
| `not hidden: title not loaded within Ns (want '<t>'; hidden N window(s): ...)` | 1 | the page did not load under that title |
| `not opened: VS Code is retired; use file-page.sh "<path>"` | 2 | `win-app.sh code ...` in any mode: VS Code is never started; the file is shown as a file page in Firefox instead |
| `not built: <reason>` | 1 | `file-page.sh` could not build the page (missing, a folder, unreadable, binary, bad line range); the evaluator quotes the line and gives the file's path in its question |
| `not hidden: <App> dialog: <its text>` | 1 | the app answered with a dialog; it is closed, never shown |
| `not <verb>: error: <message>` | 1 | a PowerShell error inside `winctl.ps1` |
| `not shown: blank window <HWND>` | 1 | the window holds no item (title is only the app's name) |
| `not shown: window <HWND> covered by ...` / `not topmost` (`...; hidden again`) | 1 | the window is not the top one at its place; it is taken off the screen again, nothing stays visible |
| `not shown: window <HWND> would overlap terminal <HWND> (...); it stays hidden` | 1 | the terminal lies over the item's place and could not be moved (`evshow.sh` moves a maximized terminal to its place first) |
| `not shown: window <HWND> opened as '<title>' now shows '<other title>' (another page was opened in it)` | 1 | a link clicked elsewhere loaded into the hidden window; the window is left alone, the item is reopened |
| `not shown: show started <time> did not finish within 100s (Windows did not run the helper)` | 1 | `evshow.sh wait` waited for a show that had started; before this line it prints `wait: show started <time> is still running after 8s ...` and keeps waiting, so a slow start is not reopened as a second window |
| `not found: N windows hold '<title>': HWND\|cloaked\|title; ...` | 1 | `win.sh find` found 0 or 2+ windows, or `win.sh me` found none (of 2+ terminals holding its marker, `me` takes the foreground one, else the topmost, and adds `me: took <HWND> of <N>`) |
| `not hidden: a full-screen game is running` | 3 | game guard; also written to `~/.cache/claude-config/game-deferred.log` |

`open-streak.sh [n=10] [firefox|page]` proves the openers: per app it opens a token file hidden (`page` builds a token `.md` through `file-page.sh` first and opens that page in Firefox), shows it at `1030 0 1530 1400`, checks place, title, cloak state and that the content area is painted, and closes it. One line per open (`open 3 firefox: shown <HWND> 1030 0 1530 1400 title-ok cloaked=0 nonblank 41.2%` or `open 3 firefox: FAIL <stage>: <reason>`), last line `streak: firefox 10/10 shown, page 10/10 shown`, exit 0 only at n/n. Each window is on screen, on top, for a few seconds at the right of the display: run it while you are not using that part of the screen (a window you minimize or cover fails stage `show`, and says so). The test windows let mouse clicks through to the window underneath, so it can run while you use the screen.

**What the evaluator records about the opens.** `plans/EVAL.md` quotes three lines per item and one for the whole eval:

> EVAL.md quotes, for EVERY item, its `hidden:`
>    line, its `elapsed N s (answer -> shown)` line and its `question emitted ... (shown -> question N s)` line verbatim, next to its
>    criterion, and the `no-flash: PASS|FAIL (...)` line once, on the line after the verdict.

The `hidden:` line says how long the window could have been visible before it was hidden (0 ms means never), `elapsed` how long the item took to show after your answer, and `no-flash: PASS` that no window came on screen before its question.

The answers are always `Works`, `Doesn't work` or `Not what I meant`, or your own words, and EVAL.md quotes your words as you typed them.

**What it writes.** `plans/EVAL.md` with a verdict, and sometimes an `## Amendments` section in `plans/PLAN.md`:

Its first lines are a title with the date and the spec's title, then:

> Verdict: ship | rerun worker | replan

Small changes you ask for during the eval are added to the spec and go to the worker; big ones go back to the planner:

> **Small: you amend the spec and send it to the worker.** The user has already said what they
> want, you can state it as one or two observable behaviors, and it needs no research and at most
> one AskUserQuestion. A colour, a label, a layout fix, a missing control, a bug, a check that
> should exist.

> **Big: the planner handles it.** A redesign, new feature or mode, a change to what done means,
> anything needing facts verified or several questions, or more than about five amendments.

**What it never does.**

> Scope: change nothing outside `plans/`: no installs, publishes, config edits, commits, pushes, `git pull`, fetch, checkout or other
> change to the repo state (if the user asks for one, record it as an amendment or "User said"); long checks run in the background.

**How it ends.** One line with the verdict, then the three next-step lines for what comes after it. For "rerun worker":

```
Next, once the plan looks right, start the worker here:
/run-agent worker "."
Without run-agent: CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1 claude --agent worker "."
```

For "replan" the lines start the planner with `"Replan based on plans/EVAL.md"`. For "ship" there is nothing left to run.

## The files in `plans/` (`agents/USAGE.txt`)

> They talk through gitignored files in `plans/`.
> Each one ends with its next step in three lines: a sentence saying when, the `/run-agent` line, and the
> plain `claude --agent` line.

- `PLAN.md`: the spec. What to build and how to tell it is right. Written by the planner, amended (small changes) by the evaluator.
- `research/`: the planner's research findings, one heading each, when it looked something up.
- `WORKER_NOTES.md`: the worker's notes: each criterion met or not, how to launch the app, `## Denied`, and the `## Waiting` or `## Stopped at usage limit` sections a relaunched worker reads first.
- `EVAL.md`: the verdict and what to fix next, in your words.
- `archive/`: older plans and evals, moved aside when a new one is written.

## Keeping this page honest

Run `helper-mcp/stamp-wiki` after editing this page or an agent file. It rewrites the `Last synced` line at the top with today's date and a short fingerprint of each agent file. The helper runs `workflow_status` at the start of every session and tells the user when the fingerprints no longer match.

Next: [Cheat Sheet](Cheat-Sheet) for the loop on one screen, or [Glossary and FAQ](Glossary-and-FAQ) for the words used here.
