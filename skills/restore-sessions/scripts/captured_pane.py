"""What a pane of the plan shows now: Claude's own screen, and the shell screen with the line that started it."""

from dataclasses import dataclass
from pathlib import Path

from live_tmux import tmux

SAVED_BY_APPLY = (
    "# shell screen saved by apply.sh right after the resume line (the live saved screen was cut by a resize):\n"
)


@dataclass
class CapturedPane:
    target: str  # where it is now, or "gone"
    command: str  # what runs in it, or "gone"
    screen: list
    shell_screen: list


def lines_of(text):
    return [line.rstrip() for line in text.splitlines()]


def read_shell_screen(pane_id, live, screen):
    """Claude draws on the alternate screen; the shell line that started it is on the saved normal one (-a)."""
    if live and live.on_alternate_screen:
        return tmux("capture-pane", "-a", "-p", "-J", "-t", pane_id) or ""
    return screen.rstrip("\n") + "\n"


def capture(folder, pane_id, target, live, session):
    """Reads both screens and keeps them as capture-<pane>.txt and capture-<pane>-shell.txt."""
    name = pane_id.lstrip("%") or "gone"
    screen = tmux("capture-pane", "-p", "-J", "-S", "-300", "-t", pane_id) if pane_id else None
    if screen is None:
        screen = "(pane gone)\n"
    shell_screen = read_shell_screen(pane_id, live, screen)
    # a resize after the resume (Windows Terminal attaching) can cut the saved line: then apply.sh's copy counts
    sent = Path(folder, f"sent-{name}.txt")
    if session and f"claude --resume {session}" not in shell_screen and sent.is_file():
        shell_screen = SAVED_BY_APPLY + sent.read_text(encoding="utf-8", errors="replace")
    Path(folder, f"capture-{name}.txt").write_text(screen, encoding="utf-8")
    Path(folder, f"capture-{name}-shell.txt").write_text(shell_screen, encoding="utf-8")
    command = live.command if live else "gone"
    return CapturedPane(target, command, lines_of(screen), lines_of(shell_screen))
