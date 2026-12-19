"""The next step for a /run-agent line: say something, start its runs, or ask about them.

Also the texts of that step (the question, the dry run) and what an answer does to the line.
"""

import os
import re
from typing import NamedTuple

from calls import answer_of, parse
from words import spans
IGNORED = "ignored: agents replace their own pane"
ALREADY_PAST = re.compile(r" \(already past\)$")
CLOSING_QUOTE = {'"': '"', "'": "'", "“": "”"}


class Say(NamedTuple):
    text: str
    code: int = 0


class Start(NamedTuple):
    runs: list


class Ask(NamedTuple):
    """kind: confirm | unsure | agent | cancel. detail: the words it is about, or the agents or jobs to choose from"""

    kind: str
    runs: list
    detail: str = ""


def split_runs(line):
    """The line cut at each lone `+` or `;` outside quotes."""
    parts, quote = [""], None
    for word in re.findall(r"\S+|\s+", line):
        if quote is None and word in ("+", ";"):
            parts.append("")
            continue
        parts[-1] += word
        for char in word:
            if quote is None:
                quote = CLOSING_QUOTE.get(char)
            elif char == quote:
                quote = None
    return [part.strip() for part in parts if part.strip()] or [""]


def job_command(line):
    """The step for `jobs`, `clean` and `cancel [<id>]`; None for a line that starts an agent."""
    first = line.split()[0].lower() if line else ""
    if first in ("jobs", "list", "scheduled", "pending"):
        return Say(answer_of("--jobs")[1])
    if first == "clean":
        return Say(answer_of("--clean")[1])
    if first != "cancel":
        return None
    ids = re.findall(r"\d+", line)[:1]
    listing = "" if ids else answer_of("--jobs")[1]
    if sum(job.startswith("#") for job in listing.splitlines()) > 1:
        return Ask("cancel", [], listing)
    code, text = answer_of("--cancel", *ids)
    return Say(text, code)


def check(line):
    """The step for a line; a dry run counts as a start."""
    step = job_command(line.strip())
    if step:
        return step
    run = parse(line.strip())
    for key, code in (("error", 2), ("at_error", 2), ("skipped", 0)):
        if run.get(key):
            return Say(run[key], code)
    if not run["agent"]:
        return Ask("agent", [run], answer_of("--list")[1])
    if not run["agent_ok"]:
        agents = answer_of("--list")[1].splitlines()
        return Say("\n  ".join([f"unknown agent: {run['agent']}\nvalid agents:", *agents]), 2)
    if run["unsure"]:
        return Ask("unsure", [run], run["unsure"][0])
    if needs_yes(run) and not run["dry"]:
        return Ask("confirm", [run])
    return Start([run])


def needs_yes(run):
    return run["confirm"] or run.get("dir_state") == "missing"  # a folder is created only after a yes


def decide(line):
    step = check(line)
    if not isinstance(step, Start) or not step.runs[0]["dry"]:
        return step
    run = step.runs[0]
    return Say((f"{IGNORED}\n" if run.get("target_ignored") else "") + "\n".join(dry_lines(run)))


# what a question about one run says when it is one of several, which ask only once
NOT_IN_A_GROUP = {
    "unsure": "could not place `{}`; retype that run (or start it on its own)",
    "agent": "no agent named; start it with planner, worker, evaluator or helper",
}


def decide_group(lines):
    """The one step for several runs."""
    runs = []
    for n, line in enumerate(lines, 1):
        step = check(line)
        if isinstance(step, Say):
            return Say(f"run {n} ({line}): {step.text}", step.code or 2)
        if isinstance(step, Ask) and step.kind == "cancel":
            return Say(f"run {n}: jobs and cancel cannot be combined with other runs", 2)
        if isinstance(step, Ask) and step.kind in NOT_IN_A_GROUP:
            return Say(f"run {n} ({line}): {NOT_IN_A_GROUP[step.kind].format(step.detail)}", 2)
        runs += step.runs
        if runs[-1]["at"] != "":
            return Say(f"run {n} ({line}): runs started together start now; schedule each run on its own", 2)
    if any(run["dry"] for run in runs):
        return Say(group_dry_text(runs))
    return Ask("confirm", runs) if any(map(needs_yes, runs)) else Start(runs)


# ---- what the user reads


def tilde(path):
    home = os.path.expanduser("~")
    return "~" + path[len(home) :] if path == home or path.startswith(home + "/") else path


def start_folder(run):
    return run.get("dir") or run.get("start") or os.getcwd()


def ignored_text(run):
    return " ignored: " + ", ".join(run["ignored"]) if run.get("ignored") else ""


def until_text(run):
    return f" until {run['until_shown']}" if run.get("until_shown") else ""


def where(run):
    return tilde(start_folder(run)) + (", will be created" if run.get("dir_state") == "missing" else "")


def question(run):
    """(header, question, the label of yes)"""
    if run["at"] != "":
        header, yes = "Schedule?", "Yes, schedule it"
        text = f"Schedule: {run['command']} at {run['at_shown']}{until_text(run)} (in {where(run)})"
    else:
        header, yes = "Run?", "Yes, replace this session"
        text = f"Replace this session with: {run['command']}  (in {where(run)})"
    if run.get("model_default"):
        text += f"  model: {run['model_default']} (default; type fable/opus to change)"
    if run["corrections"]:
        text += f" (read: {', '.join(run['corrections'])})"
    if "--continue" in run["flags"].split() and start_folder(run) != os.getcwd():
        text += f" (note: --continue resumes the latest session in {tilde(start_folder(run))}, not this one)"
    moved = f" {run['moved']}" if run.get("moved") else ""
    return header, f"{text}?{ignored_text(run)}{moved}", yes


def group_question(runs):
    commands = "; ".join(f"{run['command']} (in {where(run)})" for run in runs)
    text = f"Start {len(runs)} sessions in one new tmux window, this one left as is: {commands}?"
    return "Run?", text, f"Yes, start all {len(runs)}"


def run_lines(run):
    model = f"  ({run['model_default']}, default)" if run.get("model_default") else ""
    created = " (will be created)" if run.get("dir_state") == "missing" else ""
    moved = f" (you were in {tilde(os.getcwd())})" if run.get("moved") else ""
    return [
        f"command: {run['command']}{model}{ignored_text(run)}",
        f"dir: {tilde(start_folder(run))}{created}{moved}",
        f"run at: {run['at_shown'] or 'now'}{until_text(run)}",
    ]


def closing_lines(reset):
    return [f"usage reset: {reset or 'unavailable'}", "dry run: nothing scheduled, nothing replaced"]


def dry_lines(run):
    target = {"split": ["opens in: a new pane"], "window": ["opens in: a new tmux window"]}.get(run.get("target"), [])
    return run_lines(run) + target + closing_lines(run["reset_shown"])


def group_dry_text(runs):
    lines = []
    for n, run in enumerate(runs, 1):
        lines += [f"run {n}:", *(f"  {line}" for line in run_lines(run))]
    lines.append(f"opens in: one new tmux window, {len(runs)} panes tiled")
    return "\n".join(lines + closing_lines(next((r["reset_shown"] for r in runs if r["reset_shown"]), "")))


# ---- what an answer does to the line


def as_typed(unsure):
    """The words of an `unsure` entry as they stand in the line."""
    return ALREADY_PAST.sub("", unsure)


def replaced(line, words, new):
    """The line with <new> in place of <words>: not the inside of a longer word (the `5` of claude-opus-5-5) nor of a
    quoted prompt, though a whole quoted text may be what could not be placed."""
    before = r"(?<![\w.-])" if re.match(r"[\w.-]", words) else ""
    after = r"(?![\w.-])" if re.search(r"[\w.-]$", words) else ""
    in_quotes = [(start, end) for start, end, quoted in spans(line) if quoted]
    for found in re.finditer(before + re.escape(words) + after, line):
        start, end = found.span()
        if (start, end) in in_quotes:
            start, end = start - 1, end + 1
        elif any(left <= start < right for left, right in in_quotes):
            continue
        return f"{line[:start]}{new}{line[end:]}"
    return line


def without(line, words):
    return re.sub(r"\s+", " ", replaced(line, words, "")).strip()


def into_prompt(line, prompt, words):
    """The line with <words> moved to the end of its quoted prompt."""
    rest = without(line, words)
    for quoted in (f'"{prompt}"', f"'{prompt}'", f"“{prompt}”"):
        if prompt not in ("", ".") and quoted in rest:
            return rest.replace(quoted, f'"{prompt} {words}"', 1)
    return f'{rest} "{words}"'


def place(line, step, answer):
    """The line after the answer about words it could not place: drop them, put them in the prompt, or a replacement."""
    words = as_typed(step.detail)
    if answer.lower() in ("drop it", "drop", "d"):
        return without(line, words)
    if answer.lower() in ("part of the prompt", "prompt", "p"):
        return into_prompt(line, step.runs[0]["prompt"], words)
    return replaced(line, words, answer)
