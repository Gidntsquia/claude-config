"""Whether a resumed pane shows the Claude session that was planned for it."""

import re
from dataclasses import dataclass, field

from choose_sessions import short_path
from live_tmux import SHELLS

MODE_TEXT = {
    "auto": "auto mode on",
    "acceptEdits": "accept edits on",
    "plan": "plan mode on",
    "bypassPermissions": "bypass permissions on",
    "dontAsk": "don't ask on",
}
NOT_FOUND = re.compile(r"No conversation found|Session not found|not found.*session", re.I)


@dataclass
class Check:
    target: str
    what: str  # pet <kind> | claude <session>
    problems: list = field(default_factory=list)
    seen: str = ""  # what a pane without problems shows
    evidence: list = field(default_factory=list)  # the captured lines that show it
    changed: list = field(default_factory=list)  # label or model that differs from the transcript


def model_name(model):
    """claude-sonnet-5-5 -> Sonnet 5.5"""
    parts = re.match(r"claude-([a-z]+)-(\d+)(?:-(\d{1,2}))?(?!\d)", model)  # a longer last number is a date
    if not parts:
        return ""
    family, major, minor = parts.groups()
    return f"{family.capitalize()} {major}.{minor}" if minor else f"{family.capitalize()} {major}"


def resume_line(row):
    """The start of what apply.sh typed."""
    folder = row.cwd.replace("'", "'\\''")
    return f"cd '{folder}' && claude --resume {row.id}"


def resume_problems(row, shell_screen):
    expected = resume_line(row)
    resumes = sum("claude --resume" in line for line in shell_screen)
    last = next((line for line in reversed(shell_screen) if line.strip()), "")
    if not any(expected in line for line in shell_screen):
        yield "resume line not found on the shell screen"
    if resumes != 1:
        yield f"'claude --resume' appears {resumes} times on the shell screen"
    elif expected not in last:
        yield f"more input after the resume line: {last!r}"


def claude_errors(row, screen):
    if any(NOT_FOUND.search(line) for line in screen):
        yield "claude says the session was not found"
    if any("trust this folder" in line for line in screen[-25:]):
        yield f"Claude is asking whether to trust {short_path(row.cwd)} (answer it in that pane)"


def find_prompt(screen):
    """The line of Claude's input box, or None."""
    return max((number for number, line in enumerate(screen) if line.lstrip().startswith("❯")), default=None)


def shown_label(screen, prompt):
    """The label on the prompt box's upper border: the session's --name, else its agent."""
    label = re.search(r"─ ([^─]+?) ─+\s*$", screen[prompt - 1]) if prompt else None
    return label.group(1) if label else ""


def shown_mode(status):
    return next((mode for mode, text in MODE_TEXT.items() if text in status), "default")


def shown_model(status):
    """It may be the family alone ("Fable")."""
    model = re.search(r"\b(Opus|Sonnet|Haiku|Fable)(?: (\d+(?:\.\d+)?))?", status)
    return model.group(0) if model else ""


def check_prompt(check, row, screen, prompt):
    """Compares the input box, its label, the mode and the model with the plan."""
    status = "\n".join(screen[prompt + 1 :])
    label, mode, model = shown_label(screen, prompt), shown_mode(status), shown_model(status)
    expected_label, expected_model = row.name or row.agent, model_name(row.model)
    if screen[prompt].lstrip()[1:].strip():
        check.problems.append(f"input box is not empty: {screen[prompt].strip()!r}")
    if label != expected_label and not (row.name and label == row.agent):
        expected = expected_label or "(none)"
        check.problems.append(f"agent: expected {expected}, shows {label or '(none)'}")
        check.changed.append(f"{row.id[:8]}: agent {expected} in the transcript, {label or '(none)'} now")
    if row.mode and mode != row.mode:
        check.problems.append(f"mode: expected {row.mode}, shows {mode}")
    if row.model and model and model not in (expected_model, expected_model.split(" ")[0]):
        check.problems.append(f"model: expected {expected_model}, shows {model}")
        check.changed.append(f"{row.id[:8]}: model {expected_model} in the transcript, {model} now")
    check.seen = f"prompt shown; agent {label or '(none)'}; mode {mode}; model {model or '?'}"


def evidence(pane, prompt):
    resumes = [f"shell: {line.strip()}" for line in pane.shell_screen if "claude --resume" in line]
    box = [line.strip() for line in pane.screen[prompt - 1 : prompt + 1]] if prompt else []
    below = 0 if prompt is None else prompt + 1
    return resumes + box + [line.strip() for line in pane.screen[below : below + 3] if line.strip()]


def check_claude(row, pane):
    prompt = find_prompt(pane.screen)
    check = Check(pane.target, f"claude {row.id[:8]}", evidence=evidence(pane, prompt))
    check.problems += [*resume_problems(row, pane.shell_screen), *claude_errors(row, pane.screen)]
    if prompt is None or pane.command in SHELLS | {"gone"}:
        check.problems.append(f"no Claude prompt (pane runs {pane.command})")
    else:
        check_prompt(check, row, pane.screen, prompt)
    return check


def check_pet(row, pane):
    seen = f"pane runs {pane.command}"
    return Check(pane.target, f"pet {row.pet}", problems=[] if pane.command == "terminal-pet" else [seen], seen=seen)
