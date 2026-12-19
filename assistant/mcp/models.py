"""The fields of the tools' answers. The descriptions are read by the model that calls the tools."""

from typing import Literal

from pydantic import BaseModel, Field
from settings import STATES


class ProjectStep(BaseModel):
    name: str = Field(description="the project's folder name: how replies name it")
    path: str
    agent: str = Field(default="", description="the agent in the project's pane ('' = none open, or a plain claude)")
    state: str = Field(default="", description="that pane's state ('' = no agent pane)")
    pane_id: str = Field(default="", description="the project's agent pane, newest when it has two")
    older_panes: list[str] = Field(
        default_factory=list,
        description="ids of the project's other agent panes. They stay open: closing one takes a close order from the user that names it",
    )
    stage: str = Field(
        default="",
        description="`<agent> running` | `<agent> waiting` | `<agent> stopped` | `<agent> idle` | `<agent> next` | `worker paused` (its notes end in `## Stopped at usage limit` or `## Waiting`: it booked its own relaunch) | `stuck` | `finished` (verdict ship)",
    )
    next_agent: str = Field(
        default="",
        description="planner | worker | evaluator: the agent to start now; '' while one runs, while the user owes an answer, when stuck and when finished. Read from plans/: no PLAN.md = planner; PLAN.md newest = worker; WORKER_NOTES.md newest = evaluator; EVAL.md newest = worker (rerun worker), planner (replan) or finished (ship); a done pane's own closing line wins",
    )
    waits_on: str = Field(
        default="",
        description="its agent | the operator (start next_agent, answer the prompt, retry) | the scheduled job a paused worker comes back with | the user | nothing",
    )
    sent_back: int = Field(
        default=0,
        description="worker starts that followed an evaluator start since the project's last planner start (launches.tsv)",
    )
    stuck: bool = Field(
        default=False,
        description="the evaluator sent the worker back and it was already restarted twice: no third restart without a new order",
    )
    verdict: str = Field(
        default="", description="the verdict line of plans/EVAL.md when EVAL.md is the newest plan file"
    )
    line: str = Field(
        default="",
        description="the project said in words, project and agent first: `badminton's evaluator is waiting on your verdict`",
    )


class Pane(BaseModel):
    name: str = Field(
        description="positional name themed on the window's pet: squid/kelp/coral/oyster, cat/yarn/lazer/catnip, dog/bone/fetch/kennel, capybara/melon/mud/yuzu (one of each pet across all sessions, so a name is one pane) for top-left, top-right, bottom-left, bottom-right; spare-N for a 5th+ pane or a window without a pet. The user's orders name panes this way ('send /compact to kelp in window 1')"
    )
    session: str = Field(
        description="tmux session name; the status table groups rows by session with a `session` column before `name`"
    )
    window: int = Field(description="tmux window index")
    pane: str = Field(description="tmux address session:window.pane, e.g. 1:1.3")
    id: str = Field(description="tmux pane id (%N), stable while the pane lives; pass this as pane_ids / pane_id")
    cwd: str
    process: str = Field(description="claude | terminal-pet | bash | other leaf process")
    agent: str = Field(description="worker | planner | evaluator | helper | '' (plain claude or no claude)")
    model: str
    state: Literal[STATES]
    state_source: str = Field(
        default="screen",
        description="claude: `claude agents --json` lists a session whose pid runs under this pane with this cwd, and the state is its status (busy, waiting, idle) and waitingFor; screen: no such session was listed, so the state was read from the pane's text and can lag a redraw",
    )
    waiting_for: str = Field(
        default="",
        description="Claude Code's own word for what a waiting session waits on (permission prompt, input needed, dialog open); '' from the screen",
    )
    means: str = Field(default="", description="one sentence: what this state means in Claude Code terms")
    allowed: list[str] = Field(
        default_factory=list,
        description="the steps the operator may take on this pane as it is now; a step not listed here is refused or needs the user's order naming the pane",
    )
    why: str = Field(
        default="",
        description="when state is running: the background work still running after the turn ended, verbatim from the screen (e.g. '1 shell, 1 monitor still running'); '' for a live spinner. Show it in the state column: 'running — 1 shell, 1 monitor still running'. A running pane with a why takes text like idle; one without takes text only when the user named it (allow_running)",
    )
    tail: list[str] = Field(description="last non-blank transcript lines, ANSI stripped (3 concise, 12 detailed)")
    next_line: str = Field(default="", description="the `/run-agent <agent> …` closing line when the pane is done")
    next_agent: str = Field(default="", description="the agent named by next_line (what the pane expects next)")
    ends_with: str = Field(default="", description="closing-lines | eval-verdict | '' (why state is done)")
    prompt_text: str = Field(
        default="",
        description="text the user typed into the ❯ box and has not sent (never Claude's dim autocomplete suggestion); assistant_send clears it (Ctrl-U) before typing and reports `cleared: <text>`",
    )
    suggestion: str = Field(
        default="",
        description="Claude Code's dim autocomplete / suggestion text that sat in the ❯ box; not the user's, ignored for the state (the box counts as empty); typing dismisses it",
    )
    error: str = Field(default="", description="the error line when state is error")
    reset_text: str = Field(default="", description="the 'resets at …' words when the error is a usage limit")
    pet: str = Field(default="", description="squid | cat | dog | capybara when state is pet")
    question: str = Field(
        default="",
        description="when state is waiting/trust: the dialog's prompt text (an AskUserQuestion question, a permission prompt's header + command + 'Do you want to proceed?', a y/n line), lines joined with ' | '",
    )
    options: list[str] = Field(
        default_factory=list,
        description="when state is waiting/trust: the numbered choices as shown ('1. Squid', '2. Cat', '4. Type something.'); the highlighted one carries a leading '❯ '. Quote them to the user when you leave the question to them",
    )
    highlighted: int = Field(default=0, description="number of the highlighted option (0 = none)")
    free_option: int = Field(
        default=0,
        description="number of the free-text option ('Type something.' / 'Other' / 'Chat about this'), 0 when none: assistant_send(answer='free', text=…) delivers text through it",
    )
    question_kind: str = Field(
        default="",
        description="permission (a tool permission prompt: the operator answers Yes), trust (the folder-trust dialog: the operator answers Yes), proceed (a yes/no about going on, such as an evaluator's 'Ready for me to move windows and start?': the user's), yn (a shell (y/n) question: the user's), menu (anything else: the user's). `allowed` on the row says which it is",
    )
    held_at_launch: str = Field(
        default="",
        description="what this pane held just before the last launch into it, from launches.tsv (`<time>: worker for x went into an empty shell: process=bash cwd=~ …`); '' when no launch recorded it. When the user says a pane holds something else, answer from this and the pane's row",
    )
    judgement: bool = Field(
        default=False,
        description="true when the menu is a judgement call for the user: an evaluator's Works / Doesn't work / Not what I meant verdict, or a planner's / evaluator's choice between ideas (which, prefer, style, design…). Quote question and options to the user; the PreToolUse hook blocks assistant_send(answer=) on such a pane",
    )


class PanesResult(BaseModel):
    reply_rule: str = Field(
        default="Write no text yet: make every tool call the order needs first, without a sentence before or between them. "
        "A line that plans or names the next call (`Close the planner pane, done.`) is shown to the user too, so it stays in your thinking. "
        "Then reply once. After acting that is two sentences and 30 words at most, longer only to name something lost: the outcome, project and agent first, and what that project "
        "needs from the user. Reasons, routes, models and panes wait for `details`; other projects wait for `status`; nothing about later.",
        description="how the reply to the user is written; the same on every read",
    )
    session: str = Field(description="the tmux session the assistant itself runs in ('' outside tmux)")
    in_tmux: bool
    time_et: str
    panes: list[Pane]
    status_line: str = Field(
        default="",
        description="the brief that opens a status reply, one line per part, parts with nothing in them left out: `One thing needs you: badminton's evaluator is waiting on your verdict.` / `Running: archery and golf, both on their workers.` / `Stopped: rowing's worker stopped: API Error 429.` / `Finished: skiing's worker and curling's planner.` Built from `projects`; used word for word, and only when the user asks for status",
    )
    duplicates: list[str] = Field(
        default_factory=list,
        description="one line per project holding two or more agent panes, project first: `worker-building has two agents open: a running worker and an idle planner; the older is the worker.` The older panes' ids are in that project's `older_panes`; all of them stay open until a close order names one",
    )
    projects: list[ProjectStep] = Field(
        default_factory=list,
        description="one row per project that has an agent pane: its stage in the planner, worker, evaluator pipeline, what it waits on and the agent to start next",
    )
    note: str = Field(default="", description="truncation or environment notes for the agent")


class Project(BaseModel):
    name: str
    path: str
    plan_title: str = Field(default="", description="first heading of plans/PLAN.md, '' when no plan")
    criteria_met: int = 0
    criteria_unmet: int = 0
    notes_newer_than_plan: bool = Field(
        default=False, description="WORKER_NOTES.md is newer than PLAN.md (a worker ran after this plan)"
    )
    eval_verdict: str = Field(default="", description="the verdict line from plans/EVAL.md, '' when none")
    eval_newer_than_notes: bool = False
    panes: list[str] = Field(default_factory=list, description="pane ids (%N) whose cwd is inside this repo")
    pane_states: list[str] = Field(default_factory=list, description="state of each pane in `panes`, same order")
    stage: str = Field(
        default="", description="no-plan | planned | worked | evaluated — from which files exist and their order"
    )
    step: str = Field(
        default="",
        description="where the project stands with its pane counted in: `<agent> running` | `<agent> waiting` | `<agent> stopped` | `<agent> idle` | `<agent> next` | `worker paused` (its notes end in `## Stopped at usage limit` or `## Waiting`: it booked its own relaunch) | `stuck` | `finished` (verdict ship)",
    )
    next_agent: str = Field(
        default="",
        description="planner | worker | evaluator: the agent to start now; '' while one runs, while the user owes an answer, when stuck and when finished",
    )
    waits_on: str = Field(
        default="", description="its agent | the operator | the user | the scheduled job of a paused worker | nothing"
    )
    sent_back: int = Field(
        default=0, description="worker starts that followed an evaluator start since the last planner start"
    )
    stuck: bool = Field(
        default=False, description="sent back by the evaluator after two restarts: no third restart without a new order"
    )
    line: str = Field(default="", description="the project said in words, project and agent first")
    updated: str = Field(default="", description="newest of the three plan files, US Eastern")


class ProjectsResult(BaseModel):
    root: str
    time_et: str
    projects: list[Project]
    duplicates: list[str] = Field(
        default_factory=list,
        description="projects with two or more agent panes, the same lines as assistant_panes.duplicates",
    )
    note: str = ""
    now: str = Field(
        default="The next thing you emit is the tool call the order needs, with no text in front of it; what you worked out from these "
        "reads (which pane, what state) stays in your thinking. When the order needs no call, the reply.",
        description="what follows the two reads; the same on every read, and the last field so it is read last",
    )


class SendItem(BaseModel):
    pane_id: str
    pane: str = Field(default="", description="session:window.pane")
    state_before: str = Field(default="", description="state re-read right before typing")
    sent: bool
    accepted: bool = Field(default=False, description="after Enter the screen changed and the text left the ❯ box")
    reason: str = Field(default="", description="why nothing was typed (state, unknown pane)")
    cleared: str = Field(
        default="",
        description="text the user had typed into the ❯ box, removed with Ctrl-U before typing: a loss, said in the result's `say`",
    )
    typed: str = Field(
        default="",
        description="the line this pane got when it differs from `text`: a bare `/run-agent <agent>` line gets the model and effort of the project's last launch of that agent appended (launches.tsv). Quoted when the user asks for details",
    )
    note: str = Field(
        default="",
        description="'typed into a pane with <why>' (background work still running), 'queued behind the running turn' (spinner, allow_running), 'cleared: <text>' (typed text removed first)",
    )
    answered: str = Field(default="", description='when a dialog was answered: `"<question>" → <option>`')
    question: str = Field(default="", description="when refused because the pane is on a dialog: its question")
    options: list[str] = Field(
        default_factory=list,
        description="when refused because the pane is on a dialog: its options (quote them to the user, or call again with answer=)",
    )
    say: str = Field(default="", description="this pane's clause for the reply, project and agent first")


class SendResult(BaseModel):
    text: str
    sent: list[SendItem]
    refused: list[SendItem]
    replaced: list[str] = Field(
        default_factory=list,
        description="R1/R2: a `/run-agent` line starts an agent in the pane's project, so the project's other agent panes were ended first (one agent per project): each with state, menu, last line, transcript resumable: the detail behind `say`",
    )
    say: str = Field(
        default="",
        description="the reply's clauses for this call, project and agent first, live work that was cut off and text of the user's that was cleared included: `badminton's worker is starting`. Pane names and ids stay in the items",
    )
    time_et: str


class LaunchResult(BaseModel):
    launched: bool
    pane: str = Field(default="", description="session:window.pane of the new agent")
    pane_id: str = ""
    window_created: bool = False
    pet_pane: str = Field(default="", description="pane running the pet when a window was created")
    project: str = Field(default="", description="resolved absolute project path")
    project_created: bool = Field(default=False, description="folder was created and git-initialised now")
    siblings: list[str] = Field(
        default_factory=list,
        description="sibling repo paths named in the idea phrase; name them in the reply (they are not put in the prompt: the planner finds them when the user types the idea)",
    )
    prompt: str = Field(
        default="",
        description="the prompt argument actually passed: '' = none (planner starts fresh), '.' = run-agent's default for worker/evaluator/helper, else the directive's words",
    )
    command: str = Field(default="", description="the claude command line as typed/run")
    trust: dict = Field(default_factory=dict, description="pretrust keys written; trust_answered; final state; seconds")
    trust_answered: bool = False
    candidates: list[str] = Field(
        default_factory=list, description="when ambiguous: 2–3 folder names; nothing launched"
    )
    resumed: dict = Field(
        default_factory=dict,
        description="resume=True: id (session id), agent, model, last_time_et, last_line, transcript path",
    )
    done: bool = Field(
        default=True,
        description="false when the project's other pane could not be closed (named in note) or nothing launched",
    )
    replaced: list[str] = Field(
        default_factory=list,
        description="R1/R2: the project's other agent panes ended first (one agent per project), each with its state, the menu it sat on, its last line and that its transcript is resumable; the new agent took the most recent one's quarter. The detail behind `say`",
    )
    session_created: str = Field(
        default="", description="R5: the new tmux session made when every pet window was full ('' otherwise)"
    )
    window: dict = Field(
        default_factory=dict,
        description="R5/R6: the terminal window step for session_created: opened, placed, below (rectangle), attach (command for the user when not shown), note (why not)",
    )
    session: str = Field(
        default="",
        description="tmux session the agent landed in. One order, one window: pass it as `session` on the order's next assistant_launch so both land in the same window",
    )
    held: dict = Field(
        default_factory=dict,
        description="what the pane held just before the launch: process, cwd, agent, state, last_line, and `words` (four words at most, project first: 'an empty shell', 'a new pane', \"skiing's done worker\"): given when the user asks for details",
    )
    refused: list[str] = Field(
        default_factory=list,
        description="panes passed over or refused right before typing, each with why (a claude started there, its shell sits in another project's folder, no prompt on screen); nothing was typed into them",
    )
    took: str = Field(
        default="",
        description="all four pet windows were full: the finished pane this launch closed and reused, with its project, state and last line (transcript resumable); `say` names the project",
    )
    reused: str = Field(
        default="",
        description="the order named no model or effort, so the project's last launch of this agent supplied them, e.g. '--model opus --effort medium (from launches.tsv)'. Given when the user asks for details",
    )
    off_screen: str = Field(
        default="",
        description="set when the agent landed in a session no terminal shows; `say` says so and the reply repeats it",
    )
    free_quarters: list[str] = Field(
        default_factory=list,
        description="on a refusal: the empty shells and unfilled windows a launch could use instead",
    )
    say: str = Field(
        default="",
        description="the reply's clauses for this launch, project and agent first: `badminton's worker is running`, then a new window, a pane taken from another project, live work cut off. Pane names and ids stay in their own fields",
    )
    note: str = ""
    time_et: str = ""


class Move(BaseModel):
    pane_id: str
    from_name: str
    from_pane: str = Field(description="session:window.pane before the move")
    to_name: str
    to_window: int
    state: str = Field(default="", description="the pane's state when planned (running/waiting → needs_force)")
    last_line: str = Field(default="", description="its last screen line (for the yes/change/cancel table)")
    line: str = Field(description="`name (from) → name (to)` for the moves table")


class LayoutResult(BaseModel):
    action: str
    done: bool = Field(description="the action was carried out (false: refused or dry run)")
    dry_run: bool = False
    reason: str = Field(default="", description="why it was refused, '' when done")
    moves: list[Move] = Field(default_factory=list, description="panes moved (or, in a dry run, planned)")
    closed: list[str] = Field(
        default_factory=list,
        description="panes / windows ended, as `name (session:window.pane, %id) closed (exit)` / `closed (killed after 5 s)` or `window N`: the detail behind `say`",
    )
    say: str = Field(
        default="",
        description="the reply's clauses for this call, project and agent first: what closed, how many panes moved, live work that was cut off. Pane names and ids stay in `moves`, `closed` and `panes`",
    )
    reply_rule: str = Field(
        default="If the order needs another move or close, call it now and write nothing in between. The reply is written once, "
        "after the last call: `say` and little else, with nothing about later.",
        description="how the reply to the user is written; the same on every layout call",
    )
    windows: list[int] = Field(
        default_factory=list, description="windows touched (one phone picture each in phone mode)"
    )
    needs_force: bool = Field(
        default=False,
        description="a running/waiting pane blocks the action. When the order named that pane, window or project, the order is the yes: call again with force=True, confirmed=True and say what was cut off",
    )
    panes: list[Pane] = Field(
        default_factory=list, description="fresh assistant_panes rows for the touched windows after the action"
    )
    skipped_self: str = Field(
        default="",
        description="set when the assistant's own pane sat in the swept window / fill-gaps source and was left alone",
    )
    duplicates: list[str] = Field(
        default_factory=list,
        description="projects with two or more agent panes, as in assistant_panes; no layout action closes one of them unless a close order names it",
    )
    new_sessions: list[str] = Field(
        default_factory=list, description="tmux sessions this call opened, each with whether its window is on screen"
    )
    ambiguous: list[str] = Field(
        default_factory=list,
        description="when a bare name matched several panes: the candidates: settle from what the order and the panes say, else one AskUserQuestion",
    )
    sessions: list[str] = Field(default_factory=list, description="tmux sessions touched")
    pets: list[str] = Field(
        default_factory=list,
        description="retile: windows that shared a pet, fixed so there is one of each (`window 2:1's second squid restarted as a dog`; agent panes untouched)",
    )
    time_et: str = ""


class ScheduleResult(BaseModel):
    scheduled: bool
    line: str = Field(description="the `scheduled #N: … at <time ET> (…)` line exactly as run-agent prints it")
    job_id: int = 0
    pane_id: str = Field(default="", description="the pane the job will respawn at fire time ('' = a new window)")
    run_at_et: str = ""
    command: str = ""
    project: str = ""
    say: str = Field(
        default="",
        description="the reply's clause for this job, used word for word and joined with the "
        "other jobs' into one sentence: `#2 starts planner-building's worker at 8:00 PM`",
    )
    note: str = ""


class Job(BaseModel):
    job_id: int
    command: str
    run_at_et: str
    at_text: str
    pane_id: str = ""
    cwd: str = ""
    agent: str = ""
    runner: str = Field(default="", description="sleeping (pid N) | dead | errored: … | waiting: no pane")


class JobsResult(BaseModel):
    action: str
    jobs: list[Job]
    listing: str = Field(description="run-agent's own --jobs text (or the cancel line)")
    cancelled: str = ""
    recent: list[str] = Field(
        default_factory=list,
        description="the last lines of run-agent's jobs.log (scheduled, fired, cancelled, waiting), times ET: look here for 'the scheduled run', 'did the 9 PM job go' before asking the user anything",
    )
    five_hour_reset_et: str = Field(default="", description="when the 5-hour usage window resets (ET); '' when unknown")
    weekly_reset_et: str = Field(
        default="",
        description="when the weekly usage limit resets (ET), read from the account's usage endpoint; '' when it could not be read (usage_note says why)",
    )
    usage_note: str = Field(
        default="",
        description="where the reset times came from, with the used percentages; or why they are missing. When weekly_reset_et is '' and the user has stated the time, use theirs for the rest of the session",
    )
    note: str = ""
