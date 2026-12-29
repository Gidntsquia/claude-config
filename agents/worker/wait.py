#!/usr/bin/env python3
"""The worker's wait reminder and check allowance: a hook that tells a worker to stop waiting on a command, shows how
many seconds of long commands the round has used, and refuses a known long command once the allowance is used up.

agents/worker.md and game/worker.md start it before a Bash call (`PreToolUse`), after one that ended (`PostToolUse`)
or failed (`PostToolUseFailure`), and at a prompt (`UserPromptSubmit`). It reads the hook's JSON on stdin.

The reminder: after a foreground command that ran LONG_S seconds or more, or that slept or polled (`sleep`, `watch`,
`tail -f`, `gh run watch`) for WAIT_S or more, it prints a line as the hook's `additionalContext`.

The allowance: a long command is a Bash call of LONG_S seconds or more, `duration_ms` in the foreground, the output
file's last write minus the start in the background. Each adds its seconds to the round's total, and the worker gets
one line with that command's seconds, the round's seconds used, the allowance and what is left. With the total at or
over the allowance, a call that holds a command which took LONG_S or more earlier in this project is denied before it
starts. So is the same script with arguments not seen before, when most of its recorded runs took that long: a run with
new arguments is the next long command, not a new one. A form of the script that ended sooner stays open, so the short
form of a check can still run. The allowance is 3,600 s, or the `Check allowance: <minutes> min` line of `plans/PLAN.md`. A round starts at a
prompt the user typed; where Claude Code sends no prompt event, the round is the session.

Neither counted nor refused: a command holding the text of a `User-asked run: <command>` line of `plans/PLAN.md`, a
call that only sleeps or polls, and installs, downloads, deploys, `git` and `gh`. A subagent's call (it carries
`agent_id`) is left alone: the plan checker and the helpers have their own rules.

State and the record of every long command (time, seconds, command, counted or refused) are kept outside the project,
in `~/.claude/worker-allowance/` (`WORKER_ALLOWANCE_DIR`): `<session>.json`, `<session>.log` and the project's
`scripts-<hash>.json`.

A hook that fails must not disturb the build: on any error it prints nothing and exits 0.
"""

import contextlib
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import fcntl
except ImportError:  # Windows Python
    fcntl = None
try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

AFTER = {"PostToolUse", "PostToolUseFailure"}
LONG_S = float(
    os.environ.get("WORKER_WAIT_LONG_S") or 60
)  # a command this long is a long command, and in the foreground it could have run behind the build
WAIT_S = float(os.environ.get("WORKER_WAIT_SLEEP_S") or 5)  # a sleep or poll this long is waiting, not a settle
ALLOWANCE_S = 3600
ALLOWANCE_LINE = re.compile(r"^Check allowance: (\d+) min\b", re.M)
ASKED_LINE = re.compile(r"^User-asked run: *`?([^`\n]+?)`? *$", re.M)
NOT_USERS = ("<task-notification>", "<agent-message from=")  # a prompt that starts so was typed by nobody
# a command word that waits: after the start, a separator, `do`/`then` or an opening bracket
WAITS = re.compile(
    r"(?:^|[;&|({\n]|\bdo\b|\bthen\b)\s*(?:sleep\s+[\d.$]|watch\s|tail\s+(?:-\w*\s+)*-\w*[fF]\b|gh\s+run\s+watch\b)"
)
GO_ON = (
    "Start a run like this once, with run_in_background, and go on building something that touches neither the files "
    "under test nor what the run uses. With nothing left to build, end the turn and go on at the completion notice; "
    "read the result before the hand-off."
)
NEXT_STEP = (
    "Get the same answer by the shortest form of the check. A check you cannot make is reported as "
    '"not verified" with its reason and is not listed as met. Do not stop to ask.'
)
ENDED = re.compile(rb"\[exited with code -?\d+\]\s*$")

SEPARATORS = re.compile(r"\|\||&&|[;&|\n(){}]")
REDIRECT = re.compile(r"\d*(?:>>?|<)\s*&?[^\s;&|()]+")  # where output goes says nothing about what ran
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=\S*\s+")
SHELL_WORDS = re.compile(r"^(?:do|then|else|elif|while|until|if|time|exec|command|nohup|caffeinate(?:\s+-\w+)*)\s+")
# programs that take no time of their own: a long call is not laid at their door
SMALL = {
    "cd", "echo", "printf", "cat", "ls", "export", "set", "unset", "true", "false", "test", "[", "[[", "grep", "rg",
    "head", "tail", "sed", "awk", "mkdir", "rm", "cp", "mv", "touch", "wc", "sort", "uniq", "tr", "cut", "source",
    ".", "pwd", "date", "done", "fi", "esac", "for", "case", "read", "wait", "kill", "open", "tee", "diff", "which",
    "local", "return", "exit", "trap", "chmod", "ln", "find", "xargs", "jq", "stat", "basename", "dirname", "env",
}  # fmt: skip
WAITERS = {"sleep", "watch"}
# waiting that is nobody's choice: installs, downloads, deploys, git and gh
NOT_A_CHECK = re.compile(
    r"^(?:git|gh|curl|wget|scp|rsync)\b"
    r"|^(?:\S*/)?(?:install|deploy|download)[\w.-]*(?:\s|$)"
    r"|^(?:npm|pnpm|yarn|bun)\s+(?:install|ci|add|i)\b|^(?:pip3?|uv\s+pip|python3?\s+-m\s+pip)\s+(?:install|download)\b"
    r"|^uv\s+(?:sync|lock|add|python\s+install|tool\s+install)\b|^(?:brew|apt|apt-get|dnf|apk|winget|choco)\s"
    r"|^(?:cargo|go|gem|bundle|pod|mvn|gradle)\s+(?:install|fetch|get|mod\s+download|dependency:\S+)\b"
    r"|^docker\s+(?:pull|push)\b|^(?:vercel|netlify|fly|flyctl|wrangler|firebase)\s"
    r"|^(?:terraform|kubectl|helm)\s+(?:apply|install|upgrade|rollout)\b"
)


def folder():
    return Path(os.environ.get("WORKER_ALLOWANCE_DIR") or Path.home() / ".claude" / "worker-allowance")


def parts(command):
    """the single commands of a Bash call, without what is set or said in front of each"""
    found = []
    for part in SEPARATORS.split(REDIRECT.sub(" ", str(command))):
        part = " ".join(part.split())
        last = None
        while part != last:
            last = part
            part = SHELL_WORDS.sub("", ASSIGNMENT.sub("", part))
        if part:
            found.append(part)
    return found


def program(part):
    return part.split(" ", 1)[0].rsplit("/", 1)[-1]


def script(part):
    """what a command runs, whatever its arguments: a file by its path, a program by its name and first plain word"""
    words = part.split(" ")
    if "/" in words[0] or "." in words[0]:
        return words[0]
    plain = [word for word in words[1:] if not word.startswith("-")]
    return f"{words[0]} {plain[0]}" if plain else words[0]


def is_wait(part):
    return program(part) in WAITERS or bool(WAITS.match(part))


def checks(command):
    """the parts of a call that can be a check: not small, not a wait, not an install, download, deploy, git or gh"""
    return [
        part
        for part in parts(command)
        if program(part) not in SMALL and not is_wait(part) and not NOT_A_CHECK.match(part)
    ]


def plan_text(project):
    try:
        return (Path(project) / "plans" / "PLAN.md").read_text(encoding="utf-8")
    except OSError:
        return ""


def allowance(plan):
    line = ALLOWANCE_LINE.search(plan)
    return int(line[1]) * 60 if line else ALLOWANCE_S


def user_asked(command, plan):
    plain = " ".join(str(command).split())
    return any(" ".join(asked.split()) in plain for asked in ASKED_LINE.findall(plan))


def figures(used, most):
    """the same words in the clock and in a refusal: two different figures made a model try a refused command again"""
    return f"this round's long commands have used {used:.0f} s of the {most:.0f} s check allowance, {max(most - used, 0):.0f} s left"


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def write_json(path, value):
    scratch = path.with_name(f"{path.name}.{os.getpid()}")
    scratch.write_text(json.dumps(value), encoding="utf-8")
    os.replace(scratch, path)


def eastern(at):
    if ZoneInfo:
        with contextlib.suppress(Exception):  # no zone data on this machine
            return datetime.fromtimestamp(at, ZoneInfo("America/New_York")).strftime("%Y-%m-%d %I:%M:%S %p ET")
    return datetime.fromtimestamp(at, timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


class Round:
    """one session's state, its record and the project's long commands"""

    def __init__(self, data):
        self.dir = folder()
        self.dir.mkdir(parents=True, exist_ok=True)
        session = re.sub(r"[^\w.-]", "_", str(data.get("session_id") or "no-session"))
        self.project = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
        self.state_file = self.dir / f"{session}.json"
        self.record = self.dir / f"{session}.log"
        mark = hashlib.sha256(str(self.project).encode()).hexdigest()[:12]
        self.scripts_file = self.dir / f"scripts-{mark}.json"
        self.state = {"round": 1, "used": 0.0, "starts": {}, "open": {}, **read_json(self.state_file)}
        self.plan = plan_text(self.project)
        self.most = allowance(self.plan)

    def save(self):
        write_json(self.state_file, self.state)

    def note(self, seconds, command, what):
        line = {
            "time": eastern(time.time()),
            "round": self.state["round"],
            "seconds": round(seconds),
            "command": " ".join(str(command).split())[:300],
            "outcome": what,
            "used": round(self.state["used"]),
            "allowance": self.most,
            "project": str(self.project),
        }
        with self.record.open("a", encoding="utf-8") as record:
            record.write(json.dumps(line) + "\n")

    def short(self, command):
        """a form that ended soon, of a script that was long before, is kept: it is the short form a refusal leaves open"""
        scripts = read_json(self.scripts_file)
        known = {script(part) for part in scripts}
        new = [part for part in checks(command) if part not in scripts and script(part) in known]
        if new and not user_asked(command, self.plan):
            scripts.update(dict.fromkeys(new, 0))
            write_json(self.scripts_file, scripts)

    def count(self, seconds, command, ended_well=False):
        """a call that ended after `seconds`: the clock line when it was a long command that counts, else None"""
        if seconds < LONG_S:
            if ended_well and seconds > 0:
                self.short(command)
            return None
        found = checks(command)
        if not found or user_asked(command, self.plan):
            self.note(seconds, command, "not counted")
            return None
        scripts = read_json(self.scripts_file)
        for part in found:
            scripts[part] = max(float(scripts.get(part) or 0), round(seconds))
        write_json(self.scripts_file, scripts)
        self.state["used"] += seconds
        self.note(seconds, command, "counted")
        return f"check allowance: that command took {seconds:.0f} s; {figures(self.state['used'], self.most)}."

    def ended_behind(self):
        """the clock lines of background runs that ended since the last look"""
        lines = []
        for task, run in list(self.state["open"].items()):
            path = Path(run.get("path") or "")
            try:
                with path.open("rb") as out:
                    out.seek(max(path.stat().st_size - 80, 0))
                    over = ENDED.search(out.read())
                ended = path.stat().st_mtime
            except OSError:
                del self.state["open"][task]  # its output is gone: nothing to read a length from
                continue
            if not over:
                continue
            del self.state["open"][task]
            line = self.count(ended - float(run.get("start") or ended), run.get("command"))
            if line:
                lines.append(line.replace("that command", "the background run `" + str(run.get("command"))[:80] + "`"))
        return lines

    def refusal(self, command):
        """why this call does not start, or None"""
        if self.state["used"] < self.most or user_asked(command, self.plan):
            return None
        scripts = read_json(self.scripts_file)
        for part in checks(command):
            took = float(scripts.get(part) or 0)
            what = f"`{part[:120]}` took {took:.0f} s"
            if part not in scripts:  # arguments not seen before: the script's other runs say what to expect
                runs = [float(seconds or 0) for form, seconds in scripts.items() if script(form) == script(part)]
                long_runs = [seconds for seconds in runs if seconds >= LONG_S]
                if len(long_runs) * 2 > len(runs):
                    took = max(long_runs)
                    what = f"`{script(part)[:120]}` took up to {took:.0f} s with other arguments"
            if took >= LONG_S:
                self.note(took, command, "refused")
                return (
                    f"check allowance: not run, and nothing in this command ran (an edit chained in it included). "
                    f"{what} earlier in this project, and "
                    f"{figures(self.state['used'], self.most)}. {NEXT_STEP}"
                )
        return None


def reminder(data):
    """the wait reminder for a call that ended, or None"""
    asked = data.get("tool_input") or {}
    answer = data.get("tool_response")
    answer = answer if isinstance(answer, dict) else {}
    if asked.get("run_in_background") or answer.get("backgroundTaskId"):
        return None
    ms = data.get("duration_ms")
    took = float(ms) / 1000 if isinstance(ms, (int, float)) else None
    if WAITS.search(str(asked.get("command") or "")) and (took is None or took >= WAIT_S):
        length = "" if took is None else f" for {took:.0f} s"
        return f"worker reminder: that command slept or polled in the foreground{length}; wait with neither. {GO_ON}"
    if took is not None and took >= LONG_S:
        return f"worker reminder: that command ran {took:.0f} s in the foreground. {GO_ON}"
    return None


def before(data, now):
    """PreToolUse: the call's start is kept for a background run; a refusal, or None"""
    command = (data.get("tool_input") or {}).get("command") or ""
    why = now.refusal(command)
    if why:
        return why
    starts = now.state["starts"]
    starts[str(data.get("tool_use_id") or "")] = time.time()
    for old in sorted(starts, key=starts.get)[:-20]:  # a refused or interrupted call leaves its start behind
        del starts[old]
    return None


def after(data, now):
    """PostToolUse and PostToolUseFailure: the clock line of a foreground call; a background run is kept as open"""
    asked = data.get("tool_input") or {}
    answer = data.get("tool_response")
    answer = answer if isinstance(answer, dict) else {}
    ms = data.get("duration_ms")
    took = float(ms) / 1000 if isinstance(ms, (int, float)) else 0.0
    start = now.state["starts"].pop(str(data.get("tool_use_id") or ""), None)
    task = answer.get("backgroundTaskId")
    if task:  # also a foreground call moved behind by its timeout
        now.state["open"][str(task)] = {
            "start": start or time.time() - took,
            "path": answer.get("backgroundOutputPath"),
            "command": asked.get("command"),
        }
        return None
    if asked.get("run_in_background"):
        return None
    return now.count(took, asked.get("command"), ended_well=data.get("hook_event_name") == "PostToolUse")


def prompt(data, now):
    """UserPromptSubmit: a prompt the user typed starts a round"""
    now.state["prompts"] = now.state.get("prompts", 0) + 1
    if not str(data.get("prompt") or "").lstrip().startswith(NOT_USERS):
        now.state["round"] += 1
        now.state["used"] = 0.0


def answer_for(data):
    """what the hook prints for this input, or None"""
    event = data.get("hook_event_name")
    if data.get("agent_id"):
        return None
    if event != "UserPromptSubmit" and data.get("tool_name") != "Bash":
        return None
    if event not in AFTER and event not in ("PreToolUse", "UserPromptSubmit"):
        return None
    lines = []
    refused = None
    try:
        now = Round(data)
        lock = (now.dir / "lock").open("w")
        if fcntl:
            fcntl.flock(lock, fcntl.LOCK_EX)  # two hooks can start in the same moment
        now.state = {**now.state, **read_json(now.state_file)}
        lines = now.ended_behind()
        if event == "UserPromptSubmit":
            prompt(data, now)
        elif event == "PreToolUse":
            refused = before(data, now)
        else:
            line = after(data, now)
            if line:
                lines.append(line)
        now.save()
        lock.close()
    except Exception:  # noqa: BLE001, S110 - the allowance failing must not take the reminder with it
        pass
    if refused:
        return {
            "hookSpecificOutput": {
                "hookEventName": event,
                "permissionDecision": "deny",
                "permissionDecisionReason": refused,
            }
        }
    if event in AFTER:
        text = reminder(data)
        if text:
            lines.append(text)
    if not lines:
        return None
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": "\n".join(lines)}}


def main():
    try:
        answer = answer_for(json.load(sys.stdin))
        if answer:
            print(json.dumps(answer))
    except Exception:  # noqa: BLE001, S110 - see the last paragraph above
        pass


if __name__ == "__main__":
    main()
