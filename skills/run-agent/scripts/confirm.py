"""The confirm session: a short haiku session that asks the user and starts the run on a yes.

It knows nothing of its own. It runs `run-agent.sh --step '<line> | <answer> | ...'`, the line it was started with and
every answer so far, and follows what that prints: ask one question, run one command, or stop.
"""

import glob
import os
import re
import shlex
import shutil
import subprocess
import sys
import uuid
from typing import NamedTuple

from caller import AGENTS, agent_calls
from calls import RUN_AGENT, answer_of, make_folder, run_args, tmux_guard, trust
from clock import fmt_et, now_et
from decide import (
    Ask,
    Say,
    as_typed,
    decide,
    decide_group,
    group_question,
    place,
    question,
    split_runs,
    start_folder,
    without,
)
from group import start_group
from time_words import timey_word
from usage_window import resolve_reset
from words import spans

SEPARATOR = " | "
MOST_ANSWERS = 3
YES = ("y", "run", "run it", "schedule", "schedule it", "ok", "go")
# a yes, or the label of the yes a question offers; "yes, but with opus" is more words for the line
YES_RE = re.compile(r"yes(,? please|, schedule it|, replace this session|, start all \d+)?[.!]*")
NO = ("no", "n", "stop", "nothing")
REPLY = "Reply with exactly these lines and stop:\n"
NOTHING_CHANGED = "Reply exactly `nothing changed` and stop."
INSTALLED = os.path.expanduser("~/.claude/skills/run-agent/scripts/run-agent.sh")


class Reading(NamedTuple):
    """What an answer does: another line to decide on, or an end (run | stop | cancel, with the job's id)"""

    line: str
    end: str = ""
    job: str = ""


def timey(unsure):
    """Are these unsure words made of time words only? Then haiku settles them, and the user is not asked."""
    words = as_typed(unsure).replace("--", "").split()
    return bool(words) and all(map(timey_word, words))


def with_time(line, run, time):
    """The line with haiku's time in place of its unsure time words and of the time the parser did read."""
    for unsure in filter(timey, run["unsure"]):
        line = without(line, as_typed(unsure))
    if run["at_text"]:
        line = without(line, run["at_text"])
    return f"{line} {time}"


def is_yes(answer):
    return answer in YES or bool(YES_RE.fullmatch(answer))


def read_answer(line, step, answer):
    answer = answer.strip()
    low = answer.lower()
    if step.kind == "confirm":
        if is_yes(low):
            return Reading(line, "run")
        if low in (*NO, "cancel"):
            return Reading(line, "stop")
        more = re.sub(r"^yes\b[\s,]*(but\b\s*)?", "", answer, flags=re.I)
        return Reading(f"{line} {more}")
    if step.kind == "cancel":
        job = re.search(r"\d+", answer)
        return Reading(line, "cancel", job.group()) if job else Reading(line, "stop")
    if not answer or low in NO or (step.kind == "agent" and low == "none"):
        return Reading(line, "stop")
    if step.kind == "agent":
        return Reading(f"{answer.split()[0]} {line}")
    if low.startswith("time:"):
        return Reading(with_time(line, step.runs[0], answer[len("time:") :].strip()))
    return Reading(place(line, step, answer))


# ---- what haiku is told


def installed_path():
    """run-agent.sh under ~/.claude when that is this one: the permission rules name it so."""
    return INSTALLED if os.path.exists(INSTALLED) and os.path.samefile(INSTALLED, RUN_AGENT) else RUN_AGENT


def single_quoted(text):
    return "'" + text.replace("'", "'\\''") + "'"


def step_command(line, here):
    return f"{installed_path()} --step{' --here' if here else ''} {single_quoted(line)}"


def ask_user(header, text, options, line, here, answer):
    command = step_command(line + SEPARATOR, here)
    return (
        f'1. Call AskUserQuestion once: header "{header}", {text}{options}\n'
        f"2. Then run in Bash exactly (nothing else, no guessed command):\n   {command}<{answer}>  -- i.e. the same "
        f"words with ` | ` and {answer} appended inside the quotes, verbatim; then follow what it prints, the same way."
    )


def tell_confirm(line, step, here):
    run = step.runs[0]
    header, text, yes = question(run)
    model = run.get("model_default")
    note = f"   ({model}, default): no model typed, the run uses {model}\n" if model else ""
    return ask_user(
        header,
        f"question text exactly:\n{text}\n{note}",
        f'   options: "{yes}" and "No".',
        line,
        here,
        "the answer, Yes or No, or the free text the user typed",
    )


def tell_unsure(line, step, here):
    if timey(step.detail):
        return tell_time(line, step.runs[0], here)
    return ask_user(
        "Unsure",
        f'question "I could not place `{step.detail}` in: {line}. What is it?", ',
        'options: "Part of the prompt", "Drop it" (the user may also type a replacement).',
        line,
        here,
        "the chosen option label or the typed text",
    )


def tell_time(line, run, here):
    words = "`" + " ".join(map(as_typed, filter(timey, run["unsure"]))) + "`"
    if run["at_text"]:
        words += f" (and the parser's own reading `{run['at_text']}`, which your answer replaces)"
    return (
        f"Resolve the time words {words} in: {line} yourself, as the user would (see the current time and window reset "
        "above; no question to the user, never ask when the window ends). Then run in Bash exactly:\n"
        f"   {step_command(f'{line}{SEPARATOR}time: ', here)}<at <clock>|in <delay>>  -- the words `at 5:30 AM` or "
        "`in 2h 10m` appended after `time: ` inside the quotes; then follow what it prints, the same way."
    )


def tell_agent(line, step, here):
    options = ", ".join(f'"{agent}"' for agent in AGENTS)
    others = ", ".join(agent for agent in step.detail.split() if agent not in AGENTS)
    return ask_user(
        "Agent",
        f'question "Which agent? (also: {others})", ',
        f"options {options}.",
        line,
        here,
        "the chosen agent name",
    )


def tell_cancel(line, step, here):
    return ask_user(
        "Cancel?",
        'question "Which scheduled run do you want to cancel?", one option per line below (label `#<id>`, description '
        'the rest of the line), plus "None":\n',
        step.detail,
        line,
        here,
        "the chosen label, e.g. #12 or None",
    )


TELL = {"confirm": tell_confirm, "unsure": tell_unsure, "agent": tell_agent, "cancel": tell_cancel}


def first_prompt(line, here):
    reset, _ = resolve_reset()
    return (
        "You are the /run-agent confirm step, a short session that does exactly the steps below and nothing "
        "else. Tools: AskUserQuestion, and Bash only in the one form `run-agent.sh --step '<words>'` given to "
        "you; no file reads, no grep, no other commands, no commentary, no summary. You never print a guessed "
        'command, never offer "say run it", never read a word next to a time word as a flag.\n'
        f"Current time: {now_et()}. The 5-hour usage window resets at {fmt_et(reset)}. "
        "Read time words as the user "
        "would: tomorrow = the next calendar day even if that clock time is still ahead today; before the window "
        "= the reset time minus the span; after the window = the reset plus the span; tonight/this evening "
        "with no clock = 7 PM. Never ask when the window ends: it is written above.\n\n"
    ) + step(line, here)


# ---- its steps


def delete_transcript():
    """This session's, so that the resume picker does not fill up with confirms."""
    session = os.environ.get("RUN_AGENT_CONFIRM_ID", "")
    if not re.fullmatch(r"[0-9a-f-]{36}", session):
        return
    for path in glob.glob(os.path.join(os.path.expanduser("~/.claude/projects"), "*", f"{session}*")):
        if path.endswith(".jsonl"):
            os.remove(path)
        else:
            shutil.rmtree(path, ignore_errors=True)  # claude may still be writing into it


def run_confirmed(run, here):
    """Start the run, which replaces this pane, or schedule it; returns what haiku is to say."""
    make_folder(run)
    delete_transcript()
    code, text = answer_of(*run_args(run, here=here))
    return REPLY + (text or ("failed" if code else "started"))


def group_step(line, answers, here):
    step = decide_group(split_runs(line))
    if isinstance(step, Say):
        return REPLY + step.text
    if isinstance(step, Ask) and not answers:
        header, text, yes = group_question(step.runs)
        options = f'   options: "{yes}" and "No".'
        return ask_user(header, f"question text exactly:\n{text}\n", options, line, here, "the answer")
    if answers and not is_yes(answers[0].strip().lower()):
        return NOTHING_CHANGED
    delete_transcript()
    return REPLY + ("failed" if start_group(step.runs, here) else "started")


def line_and_answers(words):
    """`<line> | <answer> | ...` cut at each ` | ` that stands in no quotes; a quote nobody closed holds none."""
    closed = [(start, end) for start, end, quoted in spans(words) if quoted and end < len(words)]
    parts, rest = [], 0
    for found in re.finditer(re.escape(SEPARATOR), words):
        if not any(start <= found.start() < end for start, end in closed):
            parts.append(words[rest : found.start()])
            rest = found.end()
    return [*parts, words[rest:]]


def step(words, here):
    """Apply the answers in `<line> | <answer> | ...`, then run, or say what haiku does next."""
    agent_calls()
    line, *answers = line_and_answers(words)
    line = line.strip()
    if len(split_runs(line)) > 1:
        return group_step(line, answers, here)
    now = decide(line)
    for answer in answers:
        if not isinstance(now, Ask):
            break
        line, end, job = read_answer(line, now, answer)
        if end == "run":
            return run_confirmed(now.runs[0], here)
        if end == "cancel":
            return REPLY + answer_of("--cancel", job)[1]
        if end == "stop":
            return NOTHING_CHANGED
        now = decide(line)
    if isinstance(now, Say):
        return REPLY + now.text
    if not isinstance(now, Ask):
        return run_confirmed(now.runs[0], here)
    if len(answers) >= MOST_ANSWERS:
        return f"{REPLY}nothing changed\ntype it by hand with the time spelled out, e.g.: /run-agent {line}"
    return TELL[now.kind](line, now, here)


# ---- its start


def what_starts(asked, line):
    if len(asked.runs) > 1:
        return f"{len(asked.runs)} sessions"
    return asked.runs[0]["command"] if asked.runs else line


def names(asked):
    """(the session's name, its window's name) for what it asks about"""
    if len(asked.runs) > 1:
        return f"run-agent: {len(asked.runs)} agents", f"{len(asked.runs)} agents"
    if not asked.runs:
        return "run-agent: cancel", "cancel"
    run = asked.runs[0]
    folder = os.path.basename(start_folder(run))
    when = f" at {run['at_shown'].split(' (')[0]}" if run["at_shown"] else ""
    return f"run-agent: {run['agent']} {folder}{when}", f"{run['agent']}: {folder}"


def open_window(window_name, command):
    """Open it in a new window, this pane left alone; returns (where, pane) or exits."""
    pane = os.environ["TMUX_PANE"]
    r = subprocess.run(
        [RUN_AGENT, "--open", "window", pane, os.getcwd(), window_name, *command],
        check=False,
        capture_output=True,
        text=True,
    )
    if r.returncode:
        print(f"tmux could not open a window: {r.stderr.strip()}")
        sys.exit(2)
    new = r.stdout.strip()
    place_format = "#{session_name}:#{window_index}.#{pane_index}"
    shown = subprocess.run(
        ["tmux", "display", "-p", "-t", new, place_format], check=False, capture_output=True, text=True
    )
    return shown.stdout.strip() or new, new


def open_confirm(line, asked):
    """Start the confirm session: in this pane, or in a new window when the run gets its own. Returns the exit code.

    It opens in the caller's folder, so that its steps read folder words (`in ../x`) as this call did."""
    new_window = len(asked.runs) > 1 or bool(asked.runs and asked.runs[0].get("target"))
    session_name, window_name = names(asked)
    session = str(uuid.uuid4())
    command = shlex.split("--model haiku --effort low --tools Bash,AskUserQuestion")
    command = ["claude", first_prompt(line, new_window), *command, "--session-id", session, "--name", session_name]
    # after a No or a scheduled run the transcript goes here; a run that takes this pane deletes it first
    script = (
        'printf "%s\\n" "$1"; RUN_AGENT_CONFIRM_ID="$3" "${@:4}"; '
        'rm -f ~/.claude/projects/*/"$3".jsonl; rm -rf ~/.claude/projects/*/"$3"; exec "$2"'
    )
    shell = os.environ.get("SHELL", "bash")
    wrapped = ["bash", "-c", script, "run-agent", f"/run-agent {line}", shell, session, *command]
    shown = what_starts(asked, line)
    if new_window:
        place_shown, new = open_window(window_name, wrapped)
        print(f"opened new window {place_shown} ({new}): confirm there to start {shown}")
        return 0
    trust(os.getcwd())
    tmux_guard("respawn-pane")
    print(f"this pane now asks to confirm: {shown}", flush=True)
    here = ["-t", os.environ["TMUX_PANE"], "-c", os.getcwd()]
    return subprocess.run(["tmux", "respawn-pane", "-k", *here, *wrapped], check=False).returncode
