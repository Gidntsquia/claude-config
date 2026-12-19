#!/usr/bin/env -S uv run --script --quiet
# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""assistant: the MCP server (stdio) that drives planner, worker and evaluator tmux panes.

Here are the seven tools with the words the model reads; the work behind each is in the module of its name
(overview, launching, sending, layout, scheduling). Nothing writes to stdout, which is the JSON-RPC channel; the log
goes to stderr.
"""

import logging
import os
import sys
from typing import Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # the modules beside this file, also through a link

import launching  # noqa: E402
import layout  # noqa: E402
import overview  # noqa: E402
import scheduling  # noqa: E402
import sending  # noqa: E402
from models import (  # noqa: E402
    JobsResult,
    LaunchResult,
    LayoutResult,
    PanesResult,
    ProjectsResult,
    ScheduleResult,
    SendResult,
)

# not used here: the assistant project's tests read these from this module
from panes import SESSIONS_CACHE as _CS_CACHE  # noqa: E402, F401
from panes import list_panes  # noqa: E402, F401
from panes import one_pane as _one  # noqa: E402, F401
from tmux import tm  # noqa: E402, F401

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="assistant: %(message)s")

mcp = FastMCP("assistant", instructions=(
    "Operates the user's planner/worker/evaluator Claude Code sessions in tmux. Start every order with assistant_panes "
    "and assistant_projects; each pane row's `allowed` lists the steps that may be taken on it. Act with "
    "assistant_launch (a new session, into an empty shell), assistant_send (type into a done/idle pane), "
    "assistant_layout (close, move, swap, retile), assistant_schedule (later), assistant_jobs (pending runs). "
    "A refusal names the step to take instead."))


@mcp.tool(name="assistant_panes", annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                                              openWorldHint=False, idempotentHint=True))
def assistant_panes(session: str = Field(default="", description="tmux session name to limit to; '' = every session on this server"),
                    response_format: Literal["concise", "detailed"] = Field(default="concise", description="concise: last 3 transcript lines per pane; detailed: last 12")) -> PanesResult:
    """Inventory of every pane of every tmux session (list-panes -a) with its state. Call this first in every
    conversation and after every action. Each row carries `session`; the status table groups by session (a `session`
    column before `name`) and the status line counts across sessions.

    States: `running` (spinner or 'esc to interrupt' visible, even with a ❯ prompt; never type here), `done` (empty
    ❯ and the last message ends in run-agent's closing lines `/run-agent …` / `Without run-agent: claude --agent …`,
    or an evaluator verdict; eligible for `send`), `idle` (empty ❯, no closing lines; eligible for `send`),
    `waiting` (AskUserQuestion menu, permission dialog or y/n question; `question_kind` and `judgement` say whose it
    is), `trust` (folder trust / .mcp.json / hooks approval; `launch` answers these itself), `error` (429, overloaded, rate limit, usage
    limit, API error in the last 12 lines; see assistant_send retry text and assistant_schedule for usage limits),
    `idle-bash` (a shell with nothing running; `launch` may use it), `pet` (terminal-pet; never touch), `other`.
    `next_agent` on a done pane says what the pane expects next (worker after planner, evaluator after worker).
    `projects` has one row per project with an agent pane: `stage` (`worker running`, `evaluator waiting`,
    `worker stopped`, `evaluator next`, `stuck`, `finished`), `waits_on` (its agent, the operator, the user, a paused worker's scheduled job,
    nothing), `next_agent` (the agent to start now, '' when none) and `line`, the project said in words.
    `duplicates`: one plain line per project with two or more agent panes, project first; the older panes' ids are
    in that project's `older_panes`, and none is closed without a close order that names it. `suggestion` is Claude's own dim hint in a box (prompt_text stays '').
    `held_at_launch` says what a pane was just before the last launch into it.
    Example: assistant_panes() → every pane; assistant_panes(session="1", response_format="detailed") → 12 lines each.
    Outside tmux: in_tmux=false and an empty list; there is nothing to drive, which is what the user is told."""
    return overview.read_panes(session, response_format)


@mcp.tool(name="assistant_projects", annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                                                 openWorldHint=False, idempotentHint=True))
def assistant_projects(response_format: Literal["concise", "detailed"] = Field(default="concise", description="concise: only repos with a plans/ folder or an open pane; detailed: every git repo under the projects root")) -> ProjectsResult:
    """Every git repo under the projects root ($ASSISTANT_FILES, else `projects` in ~/.claude/claude-config.json, else ~/files) with its plan title, worker criteria (met/unmet from plans/WORKER_NOTES.md),
    EVAL.md verdict, stage and the panes whose cwd is that repo. Call it with assistant_panes on every 'status'.
    `stage`: no-plan (nothing in plans/), planned (PLAN.md newest: ready for a worker), worked (WORKER_NOTES newer:
    ready for the evaluator), evaluated (EVAL.md newest: fix or replan). `step`, `next_agent`, `waits_on`, `sent_back`,
    `stuck` and `line` say where the project stands with its pane counted in. "start all the workers" = every done pane
    whose project is `planned`; "run the evaluator … that are done" = done panes whose project is `worked`.
    Example: assistant_projects() ; assistant_projects(response_format="detailed") lists repos with no plans too."""
    return overview.read_projects(response_format)


@mcp.tool(name="assistant_send", annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                                             openWorldHint=False, idempotentHint=False))
def assistant_send(pane_ids: list[str] | str = Field(description="pane ids (%N) or addresses (session:window.pane) from assistant_panes, e.g. [\"%5\", \"%7\"]"),
                   text: str = Field(description="exactly what to type, e.g. '/run-agent worker' or 'Retry: the API returned 429; continue the task from where it stopped, repeating nothing already done'. Multi-line text is pasted as one block."),
                   enter: bool = Field(default=True, description="press Enter after the text (a separate send-keys)"),
                   allow_running: bool = Field(default=False, description="also type into a pane whose turn is live (state running, why ''): Claude queues the text behind the running turn. Set only when the user named that pane or project in the directive; never for batch directives"),
                   self: bool = Field(default=False, description="the directive named the assistant's own pane as the target ('type X into your own pane'); without it the PreToolUse hook blocks a send into the pane this conversation runs in"),
                   answer: str = Field(default="", description="for a pane that is `waiting`/`trust` on a dialog: which option to take. '2' = option 2 (the key is pressed; Claude Code selects and submits on the digit), 'yes'/'no' = the first option starting with that word, 'y'/'n' for a shell (y/n) question, 'free' = the free-text option ('Type something.' / 'Other' / 'Chat about this') followed by `text` and Enter — how a directive reaches a pane sitting on a menu. Answer yourself: permission prompts (yes), trust, 'ready to proceed?'-style yes/no about the agent's own work, menus you can settle from facts (tmux, the screen). Never a judgement call (evaluator verdicts Works / Doesn't work / Not what I meant, design or preference questions): quote question + options to the user instead")) -> SendResult:
    """Type text into Claude panes that are `done` or `idle`, re-checking each pane's state immediately before typing.
    Text the user typed but did not send (`prompt_text`) is cleared first with Ctrl-U and named in `say` (it is lost); a dim autocomplete `suggestion` is not the user's and needs no clearing.
    An `error` pane with a ❯ box also takes text (the retry line below). A `running` pane whose `why` is set
    (turn ended, background shell/monitor/agent/task still running) takes text like `idle`, batch directives included;
    the item carries `note: typed into a pane with <why>`. A `running` pane with `why` '' (live spinner) is refused
    unless `allow_running=True`, which you pass only when the user named that pane or project; then the item says
    `queued behind the running turn`. A `/run-agent …` line starts an agent in the pane's project, so the project's
    other agent panes (running or waiting included) are ended first and listed in `replaced` (name, state, last line,
    `transcript resumable`): one agent per project, no question asked; when one of them will not close the line is
    refused naming that pane. Any other state (waiting, trust, idle-bash, pet, other) is refused with that
    state and nothing is typed there; a pane that changed state since your dry run is therefore refused, not retried. The text is sent
    literally (`#`, `!`, quotes unchanged), then ~150 ms later Enter as its own key. The result says per pane
    sent/refused and whether the pane accepted the line (screen changed, text left the input box).
    Directive mapping: "start all the workers" → text='/run-agent worker' to every done pane whose project is planned;
    "run the evaluator on phone for all workers that are done" → text='/run-agent evaluator "phone"' to done panes
    ending in worker closing lines; "replan X" → '/run-agent planner "Replan based on plans/EVAL.md"'. Append model /
    effort / time words verbatim ("/run-agent worker opus medium after window"); a bare `/run-agent <agent>` line gets the
    model and effort of that project's last launch of the agent appended (item `typed`, note `reused opus medium, …`).
    `say` holds the reply's clauses. Rate limits (state error with 429/overloaded/API error): send exactly
    'Retry: the API returned <error>; continue the task from where it stopped, repeating nothing already done', then
    wait 1, 5, 15 min between re-checks, at most 3 attempts, logging each; a usage limit ("resets at …") is not retried:
    assistant_schedule one job per pane at the reset time instead. Every send and answer is appended to
    ~/.cache/assistant-agent/launches.tsv (time ET, pane, agent, dir, text): a log, never read as truth.
    Example: assistant_send(pane_ids=["%5"], text='/run-agent evaluator "phone"')."""
    return sending.send(pane_ids, text, enter, allow_running, self, answer)


@mcp.tool(name="assistant_launch", annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                                               openWorldHint=False, idempotentHint=False))
def assistant_launch(agent: str = Field(description="agent name: planner | worker | evaluator | helper | …"),
                     prompt: str = Field(default="", description="'' (the default) = run-agent's rule: planner starts fresh with no prompt argument, worker/evaluator/helper get '.'. Pass text only when the directive dictates a prompt (quoted words, 'tell it …'); never the idea phrase itself"),
                     project: str = Field(default="", description="absolute path (~/files/x) or an idea phrase ('a new badminton simulator (same style as archery and curling)'); '' = the current folder"),
                     flags: str = Field(default="", description="extra claude flags verbatim, e.g. '--model opus --effort medium'"),
                     window: Literal["auto", "new", "new-wt"] = Field(default="auto", description="auto: first idle shell in a 2x2 window of this session, else a new 2x2 window with a pet; new: always a new window; new-wt: new window plus a Windows Terminal tab (term-open.sh), skipped while a game runs"),
                     session: str = Field(default="", description="one order, one window: the `session` an earlier assistant_launch of the same order returned; its window is tried first"),
                     resume: bool = Field(default=False, description="'reopen / bring back / resume <project>': run `claude --resume <id>` on the project's newest interactive transcript (headless `claude -p` runs skipped), with that transcript's agent and model; `agent` is only the fallback when the transcript names none. The result's `resumed` carries session id, agent, model, last message time (ET) and last line. launched=false + note when the project has no transcript"),
                     force: bool = Field(default=False, description="take an occupied pane: the project's own agent pane is replaced (ended with /exit, transcript resumable), and with every quarter in use the oldest finished pane is closed and reused. Only with confirmed=True. Without it a launch goes into an empty shell or is refused with the free quarters named"),
                     confirmed: bool = Field(default=False, description="set with force=True when the pane to be replaced is this project's own done or idle pane and the order is to start its next agent, or when the user's order names the pane or project to replace; the PreToolUse hook blocks force=True without it")) -> LaunchResult:
    """Start a Claude agent session in tmux: resolves the project (idea phrase → ~/files/<slug>, created with git init
    when missing; siblings named in the phrase are returned, not prompted), picks a pane, pre-trusts the folder in
    ~/.claude.json, runs `claude --agent <agent> [prompt] <flags> --name
    "<agent>: <folder> (<model>)"` — the prompt follows run-agent: none for the planner (fresh session, empty box),
    '.' for worker/evaluator/helper, the directive's own words only when it dictates them —
    then watches up to 20 s and answers any folder-trust / .mcp.json / hooks dialog with the highlighted Yes (never a
    permission prompt or AskUserQuestion). A launch goes only into a pane whose state is `idle-bash`, judged by that
    state and not by the prompt character on its screen: the first free shell of a pet window (the assistant's own
    window, other attached sessions, then detached ones, `off_screen` set), a new quarter in a window with fewer than
    four panes, or, with every pet window full and a pet unused, a new tmux session opened in a terminal window below
    the user's (`session_created`, `window`; when it cannot be opened or placed `say` says it is not on screen and
    why). Free means nothing but the shell runs there and its cwd is ~, ~/files or this project; a shell sitting in
    another project's folder is that project's and is passed over (`refused`). The pane is read again right before
    typing and refused if anything started there.
    An occupied pane is taken only with force=True, confirmed=True. Without them: a project that already has an agent
    pane (done, idle, running or waiting) gets launched=false, and so does a launch with every quarter in use and no
    pet left; `say` names what is open and the free quarters, `note` the step to take instead. With them: the
    project's own agent panes are ended (`/exit`, kill after 5 s), the most recent one's quarter is reused
    (`replaced`, and `say` carries any live work cut off), and with every quarter in use the oldest done pane (then an
    idle one with an empty box) of another project is closed and reused (`took`); running, waiting and trust panes of
    other projects are left alone. When a pane will not close: done=false, launched=false, `note` names it.
    With no model or effort in `flags` the project's last launch of the same agent supplies them (`reused`).
    `candidates` non-empty (nothing launched) means the folder is ambiguous or holds unrelated content: settle it
    from assistant_projects when one candidate is plainly meant, else ask once and call again with project=<absolute path>.
    Directive: "start a planner for a new badminton simulator (same style as archery and curling)" →
    assistant_launch(agent="planner", project="a new badminton simulator (same style as archery and curling)") — no
    prompt (`siblings` are the repos the user will mention to the planner). Launched agents keep their own model
    unless the directive names one ("opus medium" → flags="--model opus --effort medium")."""
    return launching.launch(agent, prompt, project, flags, window, session, resume, force, confirmed)


@mcp.tool(name="assistant_layout", annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                                               openWorldHint=False, idempotentHint=False))
def assistant_layout(action: Literal["close", "move", "swap", "tidy", "retile", "fill-gaps"] = Field(description="close a pane (= reset its quarter to an idle shell) or a whole window; move a pane into another window (any session); swap two panes; tidy a window's layout (restores pet + 3 quarters); retile consolidates every tmux session (fill-gaps is the same action)"),
                     target: str = Field(default="", description="the pane: %id, session:window.pane (any tmux session, e.g. '1:1.2'), or a name with its window ('kelp in 1', 'coral@2', 'kelp in 1 in session 1'); for close/tidy also a window ('1:2', 'window 2', 'window 1 in session 1', 'the dog window'); '' for retile / tidy = every session"),
                     to: str = Field(default="", description="move: the destination window ('2', '1:2', 'window 1 in session 1', 'the dog window'); a bare number or pet name is looked up in `session` when given, else in the mover's session"),
                     slot: str = Field(default="", description="move: the destination quarter by name (kelp, coral, oyster…); '' = the next free one"),
                     other: str = Field(default="", description="swap: the second pane"),
                     force: bool = Field(default=False, description="close / retile a running or waiting pane anyway: when the user's order names that pane or its project, with confirmed=True; `say` then carries what was cut off"),
                     include_self: bool = Field(default=False, description="close: also end the assistant's own pane (the one this conversation runs in). Only when the directive names it outright ('close yourself', 'close the assistant', 'close window N' where it lives) and the user answered yes to `this closes me too`; a sweep never sets it"),
                     session: str = Field(default="", description="tmux session the directive named ('in session 1'): bare names / window numbers / pet names resolve there; retile / tidy with '' cover every session, a bare pane name with '' is looked up in the assistant's own session first"),
                     dry_run: bool = Field(default=False, description="retile: only plan (moves table + windows that would close); use it when the user asks what it would do, then call again without dry_run"),
                     confirmed: bool = Field(default=False, description="set with force=True when the user's order names the running/waiting pane or its project that would close or move (the order is the yes); the PreToolUse hook blocks force=True without it"),
                     self: bool = Field(default=False, description="alias of include_self: the directive named the assistant's own pane outright and the user said yes to `this closes me too`; the PreToolUse hook blocks a close of the own pane without it")) -> LayoutResult:
    """Keep every pet window at exactly pet + 3 quarters (an empty quarter is an idle shell at ~), across every tmux
    session. `close` on a pane RESETS its quarter: the Claude pane gets Escape, Ctrl-U, `/exit`, Enter (transcript
    written, resumable later), then `exit` once the shell is back, a pane still there after 5 s is killed, and the
    quarter is respawned (respawn-pane) as an idle shell with the same %id, cwd ~, so the window stays 2x2; the entry
    reads `kelp (1:1.2, %5) reset (exit)` or `reset (killed after 5 s)`. A pane outside a pet window, or a 5th+ pane,
    is removed instead (`closed (exit)`). `close` on a window ('1:2', 'window 1 in session 1', 'the dog window') ends
    every pane in it whatever it holds — pet only, pet + shells, pet + done agents — and kills the window: entries
    per pane plus `window 1:1 closed`; a session left with no windows is gone; done=false with the reason when nothing
    closed. `retile` (= 'tidy', 'tidy up', 'close the gaps', '2x2', fill-gaps) works over every session (or `session`):
    per session, agent panes move from later windows into earlier pet windows' free quarters (idle shells count as free
    and are replaced), windows left with pet + shells close, every remaining pet window gets missing shells and the
    quarters layout. Panes never cross sessions unless the directive names a destination session (`move` with
    to='1:1' / session='1' / to='the dog window' + session). It runs at once when only idle/done/error panes move;
    when a running or waiting pane would move it returns needs_force=true with those moves (state + last line in
    `moves`): moving keeps the process, so an order to retile is carried out with force=True, confirmed=True. reason 'nothing to do' = every window already
    matches. Moves keep the process (join-pane); nothing is restarted. Retile and tidy close no agent pane: two agent panes in one project are listed in `duplicates` and in `say`, and closing one takes a `close` that names it. Retile does its moves first and closes the windows left with pet + shells after; when a step fails it stops there, returns done=false and `say` names what moved, what did not and what was not attempted. A `move` returns done=true exactly when the pane ended in the window (and `slot`) asked for. `move`
    into a full window is refused with the free quarters named, and nothing moves. `swap` exchanges two panes;
    `tidy` restores a window's shape (shells into missing quarters, a 5th pane moved on) — with no target, every window.
    Rules enforced: a `pet` pane is never closed alone, moved or swapped (its window can be closed); closing or moving
    a `running`/`waiting`/`trust` pane needs force=True, confirmed=True (an order naming it is the yes); the
    assistant's own pane is skipped by sweeps (`skipped_self`) and refused with `this closes me too` until
    include_self=True. A name matching several panes comes back `ambiguous`. `done` is true only when tmux changed
    as the entries say; `say` holds the reply's clauses."""
    return layout.change_layout(action, target, to, slot, other, force, include_self, session, dry_run, confirmed, self)


@mcp.tool(name="assistant_schedule", annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                                                 openWorldHint=False, idempotentHint=False))
def assistant_schedule(agent: str = Field(description="planner | worker | evaluator | …"),
                       prompt: str = Field(default="", description="the agent's prompt, verbatim; '' = its default ('.' for worker/evaluator)"),
                       project: str = Field(default="", description="absolute path or idea phrase; '' = the pane's cwd (or the current folder)"),
                       flags: str = Field(default="", description="claude flags verbatim, e.g. '--model opus --effort medium'"),
                       at: str = Field(default="after window", description="when, in run-agent's words: 'after window' / 'after the window resets', 'at 3pm', 'in 2 hours', 'tomorrow 9am'"),
                       pane_id: str = Field(default="", description="pane (%N) that the run replaces when it fires: the done pane the directive targets. '' = open a new tmux window at fire time")) -> ScheduleResult:
    """Schedule a run for later through the production run-agent scheduler (one `scheduled #N` job; `assistant_jobs`
    lists and cancels). "start all the workers after the window resets" = one call per target pane with its pane_id;
    the reply shows every `scheduled #N` line. A usage-limit pane ("usage limit reached … resets at 3pm") gets one job
    with at="at 3pm" and pane_id=that pane. Times in the line are US Eastern. Example:
    assistant_schedule(agent="worker", project="~/files/curling_simulator", at="after window", pane_id="%7")."""
    return scheduling.schedule(agent, prompt, project, flags, at, pane_id)


@mcp.tool(name="assistant_jobs", annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                                             openWorldHint=False, idempotentHint=True))
def assistant_jobs(action: Literal["list", "cancel"] = Field(default="list", description="list pending scheduled runs, or cancel one"),
                   job_id: str = Field(default="", description="for cancel: the job number from a `scheduled #N` line, e.g. '12' or '#12'")) -> JobsResult:
    """Pending run-agent jobs (the `scheduled #N` runs) as run-agent's --jobs shows them, with pane/cwd/agent per job;
    action="cancel" with job_id removes one. Times are US Eastern. `recent` holds the
    last lines of jobs.log (what was scheduled, fired or cancelled, and when): "the scheduled run" or "the 9 PM job"
    is found there. `five_hour_reset_et` and `weekly_reset_et` are the usage limits' reset times: read them here
    before asking the user when a limit resets.
    Examples: assistant_jobs() ; assistant_jobs(action="cancel", job_id="12")."""
    return scheduling.scheduled_jobs(action, job_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
