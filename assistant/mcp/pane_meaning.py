"""What each pane state means in Claude Code's terms, and the steps the operator may take on it."""

from tmux import self_pane

CLOSE_ON_ORDER = "close on an order that names it (force=True, confirmed=True)"
CLOSE_OR_MOVE_ON_ORDER = "close or move on an order that names it (force=True, confirmed=True)"
REPLACE = "with force=True, confirmed=True (replaces this session)"

PET = (
    "The window's terminal pet, not a Claude Code session.",
    ["close its whole window on an order that names the window"],
)
EMPTY_SHELL = ("An empty shell with nothing running: a free quarter.", ["assistant_launch goes here"])
MID_TURN = (
    "Claude Code is in the middle of a turn. Text sent now is queued until the turn ends and a close cuts the turn off.",
    ["read", CLOSE_OR_MOVE_ON_ORDER],
)
TRUST = (
    "The folder-trust dialog shown before a session starts; nothing runs until it is answered.",
    ["assistant_send(answer='yes')"],
)
PERMISSION = (
    "A tool permission prompt: the session is stopped until it is answered.",
    ["assistant_send(answer='yes')", CLOSE_ON_ORDER],
)
USAGE_LIMIT = (
    "The session stopped at the usage limit; nothing runs in it until the reset.",
    ["assistant_schedule(at=<the reset time>, pane_id=<this pane>)", "close", "move"],
)
API_ERROR = (
    "The turn stopped on an API error (429, overload); the session and its history are intact.",
    ["assistant_send of the retry line, three times a pane at most", "close", "move"],
)
IDLE = (
    (
        "Claude Code sits at an empty prompt with no closing lines: a session just opened, or a turn that ended "
        "without a handoff."
    ),
    ["assistant_send", f"assistant_launch for this project {REPLACE}", "close", "move"],
)
UNREADABLE = (
    "Not a shell at rest and not a readable Claude Code screen.",
    ["read again with response_format='detailed'"],
)
OWN_PANE = ("This is the operator's own session.", ["nothing: it is left out of every close, move and retile"])
FIXED = {"pet": PET, "idle-bash": EMPTY_SHELL, "trust": TRUST, "idle": IDLE}


def pane_meaning(pane: dict) -> tuple[str, list[str]]:
    """(what the state means, the steps allowed on it)"""
    state = pane["state"]
    if pane["id"] == self_pane():
        return OWN_PANE
    if state in FIXED:
        return FIXED[state]
    if state == "running":
        return _background_work(pane["why"]) if pane["why"] else MID_TURN
    if state == "waiting":
        if pane["question_kind"] == "permission" and not pane["judgement"]:
            return PERMISSION
        return _question(pane["agent"])
    if state == "error":
        return USAGE_LIMIT if pane["reset_text"] else API_ERROR
    if state == "done":
        return _closing_lines(pane["next_agent"])
    return UNREADABLE


def _background_work(work: str) -> tuple[str, list[str]]:
    return (
        f"The turn ended but background work ({work}) will wake the session; a close loses that work, since "
        "background tasks do not come back on resume.",
        ["read", "assistant_send (it takes text like an idle session)", CLOSE_OR_MOVE_ON_ORDER],
    )


def _question(agent: str) -> tuple[str, list[str]]:
    questions = {
        "evaluator": "an evaluator's question about the user's desk or its verdict",
        "planner": "a planner's question about the design",
    }
    return (
        f"The session is stopped on {questions.get(agent, 'a question')}: the answer is the user's, and a close "
        "loses the question.",
        [
            "quote the question and its options to the user",
            "close on an order that names this pane (force=True, confirmed=True)",
        ],
    )


def _closing_lines(next_agent: str) -> tuple[str, list[str]]:
    naming = f" naming the {next_agent} as next" if next_agent else ""
    return (
        f"The agent ended its turn with its closing lines{naming}; the session stays open until something replaces it.",
        [
            "assistant_send of its `/run-agent` line",
            f"assistant_launch of this project's next agent {REPLACE}",
            "close",
            "move",
        ],
    )
