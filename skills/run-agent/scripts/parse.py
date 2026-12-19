#!/usr/bin/env python3
"""What a /run-agent line asks for, as one JSON block: agent, prompt, folder, flags, time, what is unsure, and the
command that runs it.

parse.py <line>                                print the block
parse.py --reset | --reset-shown               when the 5-hour window resets: the epoch, or 8:20 PM ET (<source>)
parse.py --window-reset                        <epoch> TAB <live | assumed (now + 5 h)>, for an "after window" run
parse.py --check-flags <agent> <folder> [...]  claude's flags without the values it would refuse, NUL-terminated:
                                               first what was dropped, then the flags to pass
"""
import json
import os
import re
import shlex
import subprocess
import sys

import startdir
from agent_defaults import default_for, ignored_note
from clock import fmt_et, fmt_in, fmt_short
from request import Request
from usage_window import resolve_reset, window_reset
from words import accepted

RUN_AGENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run-agent.sh")
DEFAULT_PROMPT_AGENTS = ("worker", "evaluator", "helper")  # started with "." when the line has no prompt


def list_agents():
    r = subprocess.run([RUN_AGENT, "--list"], stdout=subprocess.PIPE, text=True, timeout=10, check=True)
    return [line.strip() for line in r.stdout.splitlines() if line.strip()]


def check_flags(agent, folder="", *flags):
    """[what was dropped, then each flag to pass]: a --model or --effort value claude would refuse is left out, a
    typo in one put right."""
    kept, dropped, rest = [], [], list(flags)
    while rest:
        flag = rest.pop(0)
        joined = re.match(r"^(--model|-m|--effort)=(.*)$", flag)
        if joined:
            flag, value = joined.groups()
        elif flag in ("--model", "-m", "--effort") and rest:
            value = rest.pop(0)
        else:
            kept.append(flag)
            continue
        kind = "effort" if flag == "--effort" else "model"
        taken = accepted(kind, value)
        if taken is None:
            dropped.append(ignored_note(kind, value, agent, folder))
        else:
            kept += [flag, taken]
    return [", ".join(dropped), *kept]


def with_note(text, note):
    return f"{text} ({note})" if note else text


def add_folder(block, request):
    if len(request.dirs) > 1:
        block["error"] = "usage: two directories: " + ", ".join(request.dirs)
    elif request.dirs:
        r = subprocess.run([RUN_AGENT, "--resolve", request.dirs[0]], capture_output=True, text=True)
        if r.returncode == 0:
            block["dir"], block["dir_state"] = r.stdout.rstrip("\n").split("\t")
        else:
            block["error"] = (r.stderr or r.stdout).strip()
    block["dir_typed"] = request.dirs[0] if request.dirs else ""


def add_reset(block, time):
    """Put the window's reset into the block and settle the time of a run that hangs on it."""
    if time.kind == "window":
        reset, source = window_reset(time.now)
        note = "" if source == "live" else source
    else:
        reset, note = resolve_reset(time.now)
    block["reset"] = int(reset)
    block["reset_shown"] = with_note(fmt_et(reset), note)
    if note:
        block["reset_note"] = note
    if time.kind == "window":
        time.at = reset
    elif time.kind == "relwin":
        time.at = reset + time.offset
        time.note += f" {fmt_short(reset)}" + (f", {note}" if note else "")
        if time.at <= time.now:
            block["at_error"] = f"{time.at_text} = {fmt_et(time.at)}, already past (window resets {fmt_et(reset)})"
            time.at = None


def add_time(block, request):
    time = request.time
    if request.dry or time.kind in ("window", "relwin"):  # only these show the reset, and asking takes a second
        add_reset(block, time)
    if time.at is not None:
        block["at"] = int(time.at)
        source = f" {block['reset_note']}" if time.kind == "window" and "reset_note" in block else ""
        block["at_shown"] = f"{fmt_et(time.at)}{source} ({time.note or time.at_text}, {fmt_in(time.at, time.now)})"
    if time.until is not None:
        block["until"] = int(time.until)
        block["until_shown"] = fmt_et(time.until)
        block["until_text"] = time.until_text
        if block["reset"] and time.until < block["reset"]:
            block["skipped"] = f"skipped: reset {block['reset_shown']} is after until {block['until_shown']}"


def add_start(block):
    """The folder the run starts in, returned; in the block only when it is not the caller's own."""
    if block["dir"]:
        return block["dir"]
    here = startdir.here()
    start = startdir.start_dir(here)
    moved = startdir.note(start, here)
    if moved:
        block["start"], block["moved"] = start, moved
    return start


def shown_command(block, flags, has_prompt):
    """The claude command as the user is shown it, the prompt and the name in quotes."""
    shown = f"claude --agent {block['agent']}"
    if has_prompt:
        shown += f' "{block["prompt"]}"'
    for before, flag in zip([""] + flags, flags):
        shown += f' "{flag}"' if before in ("--name", "-n") else f" {flag}"
    return shown


def run_words(block, request):
    """The words after run-agent.sh that start this run; `S` stands for run-agent.sh."""
    time = request.time
    words = ["S", request.agent]
    if has_prompt(request):
        words.append(block["prompt"])
    if block["dir"]:
        words += ["--cwd", block["dir"]]
    if block["at"] != "":
        words += ["--at", str(block["at"]), "--at-text", time.at_text]
        if time.kind == "window":
            words.append("--window")
        if time.note:
            words += ["--at-shown", block["at_shown"]]
        if block["until"] != "":
            words += ["--until", str(block["until"])]
    if request.target:
        words += ["--target", request.target]
    if "ignored" in block:
        words += ["--ignored", ", ".join(block["ignored"])]
    return words + (["--", *request.flags] if request.flags else [])


def add_command(block, request):
    start = add_start(block)
    agent, flags = request.agent, list(request.flags)
    models = [value for flag, value in zip(flags, flags[1:]) if flag in ("--model", "-m")]
    block["model_default"] = default_for("model", agent, start) if agent and not models else ""
    if agent and request.ignored:
        block["ignored"] = [ignored_note(kind, value, agent, start) for kind, value in request.ignored]
    if agent and not any(flag in ("--name", "-n") or flag.startswith("--name=") for flag in flags):
        model = models[-1] if models else block["model_default"]
        flags += ["--name", f"{agent}: {os.path.basename(start)} ({model})"]
    block["command"] = shown_command(block, flags, has_prompt(request))
    if request.target:
        block["target"] = request.target
    if request.target_ignored:
        block["target_ignored"] = 1
    block["run"] = shlex.join(run_words(block, request))


def has_prompt(request):
    """An empty one counts: `worker ""` starts a worker that waits."""
    return request.prompt is not None or request.agent in DEFAULT_PROMPT_AGENTS


def describe(line):
    """The JSON block of a line. A key that says something unusual is there only when it applies."""
    agents = list_agents()
    request = Request(line, agents)
    block = {
        "agent": request.agent,
        "agent_ok": request.agent in agents,
        "prompt": "." if request.prompt is None and has_prompt(request) else request.prompt or "",
        "dir": "",
        "dir_state": "",
        "flags": shlex.join(request.flags),
        "confirm": request.confirm,
        "at": "",
        "at_text": request.time.at_text,
        "at_shown": "",
        "until": "",
        "until_shown": "",
        "reset": "",
        "reset_shown": "",
        "corrections": request.corrections,
        "unsure": request.unsure,
        "dry": request.dry,
    }
    add_folder(block, request)
    add_time(block, request)
    add_command(block, request)
    return block


def main(argv):
    mode = argv[0] if argv else ""
    if mode == "--reset":
        print(int(resolve_reset()[0]))
    elif mode == "--reset-shown":
        reset, note = resolve_reset()
        print(with_note(fmt_et(reset), note))
    elif mode == "--window-reset":
        print("{}\t{}".format(*window_reset()))
    elif mode == "--check-flags":
        print("\0".join(check_flags(*argv[1:])), end="\0")
    else:
        print(json.dumps(describe(" ".join(argv)), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
