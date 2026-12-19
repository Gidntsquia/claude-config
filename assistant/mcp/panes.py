"""Every tmux pane with its state, its short name and its agent."""

from folders import project_name, tilde
from pane_meaning import pane_meaning
from processes import ProcessTable
from sessions import apply_session, claude_sessions
from settings import log
from tmux import inspect_pane, pane_rows, self_pane, tm

THEMES = {
    "squid": ["squid", "kelp", "coral", "oyster"],
    "cat": ["cat", "yarn", "lazer", "catnip"],
    "dog": ["dog", "bone", "fetch", "kennel"],
    "capybara": ["capybara", "melon", "mud", "yuzu"],
}


def list_panes(session: str = "") -> list[dict]:
    sessions = claude_sessions()
    processes = ProcessTable()
    panes = []
    for row in pane_rows(session):
        pane = inspect_pane(row, processes=processes)
        apply_session(pane, sessions)
        panes.append(pane)
    _name_panes(panes)
    for pane in panes:
        pane["means"], pane["allowed"] = pane_meaning(pane)
    return panes


def _name_panes(panes: list[dict]) -> None:
    """Name every pane by its place and write it to the tmux option @name, never to the title. In a window whose
    top-left pane is a pet the four quarters take the pet's four words; every other pane is spare-1, spare-2, …"""
    tmux_names = {pane["id"]: pane["name"] for pane in panes}
    for session, window in {(pane["session"], pane["window"]) for pane in panes}:
        placed = window_panes(panes, session, window)
        quarters = placed[:4] if placed[0]["state"] == "pet" else []
        for pane, name in zip(quarters, quarter_names(placed[0]), strict=False):
            pane["name"] = name
        spares = sorted(placed[len(quarters) :], key=lambda pane: pane["index"])
        for number, pane in enumerate(spares, 1):
            pane["name"] = f"spare-{number}"
    for pane in panes:
        if tmux_names[pane["id"]] != pane["name"]:
            try:
                tm("set-option", "-p", "-t", pane["id"], "@name", pane["name"])
            except RuntimeError as e:  # the pane closed meanwhile
                log.warning("@name %s: %s", pane["id"], e)


def quarter_names(pet: dict) -> list[str]:
    """the four names a window's panes take from the pet pane in its top-left"""
    return THEMES.get(pet["pet"], THEMES["squid"])


def window_panes(panes: list[dict], session: str, window: int) -> list[dict]:
    """one window's panes from top left to bottom right"""
    in_window = [p for p in panes if p["session"] == session and p["window"] == window]
    return sorted(in_window, key=lambda p: (p["top"], p["left"]))


def is_pet_window(panes: list[dict], session: str, window: int) -> bool:
    placed = window_panes(panes, session, window)
    return bool(placed) and placed[0]["state"] == "pet"


def is_agent_pane(pane: dict) -> bool:
    """a Claude pane that belongs to a project: not a pet, not a bare shell, not the assistant's own pane"""
    return (
        pane["process"] == "claude" and pane["state"] not in ("pet", "idle-bash", "other") and pane["id"] != self_pane()
    )


def is_shell(pane: dict) -> bool:
    return pane["state"] == "idle-bash" and pane["id"] != self_pane()


def is_busy(pane: dict) -> bool:
    return pane["state"] in ("running", "waiting", "trust")


def mention(pane: dict) -> str:
    return f"{pane['name']} ({pane['pane']}, {pane['id']})"


def whose(pane: dict) -> str:
    """`shop's worker`"""
    return f"{project_name(pane['cwd'])}'s {pane['agent'] or 'agent'}"


def last_line(pane: dict, length: int) -> str:
    return pane["tail"][-1].strip()[:length] if pane["tail"] else ""


def held_before(pane: dict) -> dict:
    """what a pane holds just before a launch goes into it; `words` is the form a reply quotes"""
    if pane["state"] == "idle-bash":
        words = "an empty shell"
    elif pane["process"] == "claude":
        words = f"{project_name(pane['cwd'])}'s {pane['state']} {pane['agent'] or 'claude'}"
    else:
        words = f"a running {pane['process'] or 'program'}"
    return {
        "process": pane["process"],
        "cwd": tilde(pane["cwd"]),
        "agent": pane["agent"],
        "state": pane["state"],
        "last_line": last_line(pane, 120),
        "words": words,
    }


def held_text(held: dict) -> str:
    return (
        f"{held['words']}: process={held['process'] or '-'} cwd={held['cwd'] or '-'} agent={held['agent'] or '-'} "
        f"state={held['state'] or '-'} last={held['last_line']}"
    )
