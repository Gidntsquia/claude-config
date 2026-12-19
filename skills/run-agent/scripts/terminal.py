"""run-agent typed in a terminal: the questions are asked right there, or in a tmux popup."""

import os
import re
import shlex
import subprocess
import tempfile

from caller import agent_calls
from calls import answer_of, start, tmux_guard
from decide import IGNORED, Ask, Say, as_typed, decide, decide_group, group_question, place, question, split_runs
from group import start_group
from words import in_quotes


def ask_in_popup(prompt):
    with tempfile.NamedTemporaryFile("r", encoding="utf-8") as answer:
        read = shlex.join(["bash", "-c", 'read -r -p "$1" a; printf %s "$a" > "$2"', "run-agent", prompt, answer.name])
        tmux_guard("display-popup")
        subprocess.run(["tmux", "display-popup", "-E", "-w", "90%", "-h", "5", "-T", " run-agent ", read], check=False)
        return answer.read().strip()


def ask_line(prompt):
    """One line from the user; None when there is no terminal and no tmux to ask in."""
    try:
        # opened twice, not with "r+": python 3.14 refuses that for a terminal, which cannot seek
        with open("/dev/tty", "w", encoding="utf-8") as out, open("/dev/tty", encoding="utf-8") as tty:
            out.write(prompt)
            out.flush()
            return tty.readline().strip()
    except OSError:  # no terminal
        return ask_in_popup(prompt) if os.environ.get("TMUX") else None


def typed_line(words):
    """The words as one line; the shell took the quotes off a prompt with spaces, so they are put back."""

    def quoted(word):
        if word and not re.search(r"\s", word):
            return word
        return f"'{word}'" if '"' in word and not re.search("['’‘]", word) else in_quotes(word)

    return " ".join(map(quoted, words))


def unless_refused(prompt, go):
    """Ask, and on a yes call go(); returns the exit code."""
    answer = ask_line(f"{prompt} [y/N] ")
    if answer is None:
        print("no terminal to confirm in; drop `confirm` to run without asking")
        return 2
    if answer.lower() not in ("y", "yes"):
        print("nothing changed")
        return 0
    return go()


def confirm(run):
    in_tmux = os.environ.get("TMUX")
    if not in_tmux and run["at"] == "":  # nothing can start here: run-agent.sh prints the command to run
        return start(run)
    text = question(run)[1]
    if not in_tmux or run.get("target"):
        text = text.replace("Replace this session with:", "Start:" if run.get("target") else "Run:")
    return unless_refused(text, lambda: start(run))


def cancel(listing):
    print(listing)
    jid = ask_line("cancel which id (empty = none)? ")
    if not jid:
        print("nothing changed")
        return 0
    code, text = answer_of("--cancel", jid)
    print(text)
    return code


def ask_agent(line, step):
    """The line with an agent in front, or None when none was named."""
    agent = ask_line(f"which agent ({', '.join(step.detail.split())})? ")
    return f"{agent} {line}" if agent else None


def ask_unsure(line, step):
    """The line with its unplaced words settled, or None when the user stops."""
    answer = ask_line(
        f"I could not place `{as_typed(step.detail)}`. [d]rop it, put it in the [p]rompt, or type a replacement "
        "(empty = stop): "
    )
    return place(line, step, answer) if answer else None


def group_cli(lines):
    step = decide_group(lines)
    if isinstance(step, Say):
        print(step.text)
        return step.code
    if isinstance(step, Ask) and os.environ.get("TMUX"):
        return unless_refused(group_question(step.runs)[1], lambda: start_group(step.runs))
    return start_group(step.runs)


def cli(words):
    line = typed_line(words)
    lines = split_runs(line)
    if agent_calls() and len(lines) > 1:
        print(IGNORED)
        return 2
    if len(lines) > 1:
        return group_cli(lines)
    while line is not None:
        step = decide(line)
        if isinstance(step, Say):
            print(step.text)
            return step.code
        if not isinstance(step, Ask):
            return start(step.runs[0])
        if step.kind == "confirm":
            return confirm(step.runs[0])
        if step.kind == "cancel":
            return cancel(step.detail)
        line = ask_agent(line, step) if step.kind == "agent" else ask_unsure(line, step)
    print("nothing changed")
    return 0
