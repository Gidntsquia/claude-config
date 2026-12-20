"""A layout as the rows of plan.tsv and the steps of ops.tsv that apply.sh runs."""

from layout import session_order
from planned_pane import PlannedPane


def how(pane):
    if pane.role == "pet-existing":
        return "existing pet"
    return "new pane" if pane.is_new else "idle shell reused"


def planned(window, pane):
    role = "claude" if pane.role == "claude" else "pet"
    row = PlannedPane(f"{window.name}.{pane.index}", role, how(pane), pane.key)
    if role == "pet":
        row.pet = pane.pet
        return row
    candidate = pane.candidate
    row.id, row.cwd = candidate.id, candidate.cwd
    row.agent, row.model, row.mode = candidate.agent, candidate.model, candidate.mode
    row.midtask, row.name = candidate.midtask, candidate.name
    return row


def plan_rows(windows):
    return [planned(window, pane) for window in windows for pane in window.in_order() if pane.role]


def window_steps(window, comes_with_session):
    if not window.exists:
        if not comes_with_session:
            yield "new-window", window.session, window.index
        yield "first-pane", window.name, window.panes[0].key
    for operation, *keys in window.steps:
        yield operation, window.name, *keys
    yield "layout", window.name
    for pane in window.in_order():
        if pane.role == "pet":
            yield "pet", window.name, pane.key, pane.pet
        elif pane.role == "claude":
            yield "resume", window.name, pane.key, pane.candidate.cwd, pane.candidate.id, pane.candidate.model


def plan_steps(layout):
    new_sessions = sorted(layout.new_sessions, key=session_order)
    first_window = {session: min(layout.sessions[session]) for session in new_sessions}
    windows = layout.changed_windows()
    for session in new_sessions:
        yield "new-session", session, first_window[session]
    for window in windows:
        yield from window_steps(window, first_window.get(window.session) == window.index)
    for session in new_sessions:
        yield "wt", session
    # a Windows Terminal window shows one tmux window, so each gets its own; apply.sh passes over one already shown
    for window in windows:
        if window.is_filled:
            yield "show", window.session, window.index
