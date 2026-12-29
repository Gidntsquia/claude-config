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
over the allowance, a call that would be another slow run is denied before it starts; all other work goes on. A
command is a slow run when its last run took LONG_S or more, or when it was not seen before and asks for the same kind
of run as one that did (`like`): the same script with as many arguments, and no new option, dropped flag or clearly
smaller value, so `--help` or a smaller level starts. A long call that held several commands charges the one that is
known to be slow; where nobody can say which it was, only that same set of commands is refused again. The text of a
written file or an inline program is no command. The allowance is 3,600 s, or the `Check allowance: <minutes> min`
line of `plans/PLAN.md`. A round starts at a prompt the user typed; where Claude Code sends no prompt event, the round is
the session.

The aims: after a Bash call that left a new `test/results/last-times.tsv` in the project (test/run writes it at the
end of every run), it names each test that took longer than `aim_test` of the project's `test/limits.txt`, slowest
first, AIM_MOST at most and then how many more, with the test's seconds, the aim and the machine's state; then the
run itself when a full run took longer than `aim_run`. test/run prints no such line: the aim is where a test is
expected to sit, and only the maximums beside it fail a run. With nothing over an aim it adds no line.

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
import shlex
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
TIMES = Path("test") / "results" / "last-times.tsv"
AIMS = Path("test") / "limits.txt"
AIM_MOST = 5  # the tests over their aim that are named; the rest are a count
AIM_WHY = (
    "An aim is where a test is expected to sit; the maximum beside it in test/limits.txt is a fault. Before the "
    "hand-off, make a named test cheaper when your change touched it or the code it runs, and name the others in "
    "your notes."
)
NEXT_STEP = (
    "Get the same answer by the shortest form of the check. A check you cannot make is reported as "
    '"not verified" with its reason and is not listed as met. Do not stop to ask.'
)
ENDED = re.compile(rb"\[exited with code (-?\d+)\]\s*$")

ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
HEREDOC = re.compile(r"<<(-?)[ \t]*(?:'([^'\n]*)'|\"([^\"\n]*)\"|\\?([^\s;&|<>()]+))")
# words in front of a command that are not the command
LEADS = {"do", "then", "else", "elif", "while", "until", "if", "time", "exec", "command", "nohup", "env", "nice",
         "caffeinate", "timeout", "gtimeout", "!", "{", "}"}  # fmt: skip
LOOPS = {"for", "while", "until"}
MAYBE = {"if", "case", "while", "until", "for"}  # what follows may not have run
# programs whose next plain word says what runs
RUNNERS = {"run", "exec", "python", "python3", "bash", "sh", "zsh", "node", "ruby", "perl", "uv", "uvx", "npx", "npm",
           "pnpm", "yarn", "bun", "deno", "poetry", "cargo", "go", "docker", "compose"}  # fmt: skip
SUBCOMMAND = re.compile(r"^[a-z][a-z:_-]*$")
LONG_WORD = 200  # a word longer than this is a program or a text: its mark stands for it
# programs that take no time of their own: a long call is not laid at their door
SMALL = {
    "cd", "echo", "printf", "cat", "ls", "export", "set", "unset", "true", "false", "test", "[", "[[", "grep", "rg",
    "head", "tail", "sed", "awk", "mkdir", "rm", "cp", "mv", "touch", "wc", "sort", "uniq", "tr", "cut", "source",
    ".", "pwd", "date", "done", "fi", "esac", "for", "case", "read", "wait", "kill", "open", "tee", "diff", "which",
    "local", "return", "exit", "trap", "chmod", "ln", "find", "xargs", "jq", "stat", "basename", "dirname", "env",
    "in", "select", "function", "shift", "declare", ":", "break", "continue",
}  # fmt: skip
WAITERS = {"sleep", "watch"}
LOOP = "(a loop)"  # stands for the loop of a long call: its commands may be quick one by one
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


def mark(text, sign="#"):
    return sign + hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:12]


class Call:
    """A Bash call read as the shell reads it: `parts`, each command as its words, without quotes, comments, redirects
    and the text of written files. A program given as text (`python3 - <<EOF`, `python3 -c`) carries a mark of that
    text, and so does a command that runs a file this same call wrote. `loops`: a loop stands in it. `all_ran`: a
    good end means that every part ran and ended."""

    def __init__(self, command):
        self.text = str(command)
        self.at = 0
        self.parts = []
        self.words = []
        self.close = ""  # what ends the commands being read
        self.waiting = []  # heredocs whose text starts on the next line: (end word, strip tabs, part number, file)
        self.functions = set()
        self.written = {}  # a file this call writes from a heredoc: the mark of its text
        self.loops = False
        self.all_ran = True
        self.commands("")
        self.parts = [
            [*part, *(self.written[path] for path in map(os.path.normpath, part) if path in self.written)]
            for part in self.parts
            if part and part[0] not in self.functions and not plain(part)[0].startswith("$(")
        ]

    def end_part(self):
        words, self.words = self.words, []
        if words and words[0] in LOOPS:
            self.loops = True
        if words and words[0] in MAYBE:
            self.all_ran = False
        self.parts.append(bare(words))

    def commands(self, close):
        """reads commands up to `close`, the bracket or backtick that ends them, or to the end"""
        text = self.text
        outer, self.words = self.words, []
        around, self.close = self.close, close
        while self.at < len(text):
            char = text[self.at]
            if close and char == close:
                self.at += 1
                break
            if char == "\n":
                self.end_part()
                self.at += 1
                self.heredocs()
            elif char in " \t\r":
                self.at += 1
            elif char == "#":
                end = text.find("\n", self.at)
                self.at = len(text) if end < 0 else end
            elif char in ";&|":
                if text.startswith("&>", self.at):
                    self.at += 1
                    continue
                pair = text[self.at : self.at + 2]
                if pair == "||" or (char == "&" and pair != "&&"):
                    self.all_ran = False
                self.end_part()
                self.at += 2 if pair in ("&&", "||", ";;", "|&") else 1
            elif text.startswith("((", self.at):
                end = text.find("))", self.at)
                self.at = len(text) if end < 0 else end + 2
            elif char == "(":
                self.at += 1
                if self.words and re.match(r"^\w+\+?=$", self.words[-1]):  # a list: name=(a b)
                    end = text.find(")", self.at)
                    self.at = len(text) if end < 0 else end + 1
                elif len(self.words) == 1 and re.match(r"\s*\)", text[self.at :]):  # name() { ... }
                    self.functions.add(self.words.pop())
                    self.all_ran = False
                    self.at = text.index(")", self.at) + 1
                else:
                    self.commands(")")
            elif char == ")":  # a pattern of `case`
                self.words = []
                self.at += 1
            elif char in "<>":
                self.redirect()
            else:
                word = self.word()
                if not (word.isdigit() and text[self.at : self.at + 1] in ("<", ">") and self.at < len(text)):
                    self.words.append(word)
        self.end_part()
        self.words = outer
        self.close = around

    def redirect(self):
        """a redirect says nothing about what runs, but for a heredoc's text and the file it goes to"""
        text = self.text
        here = None if text.startswith("<<<", self.at) else HEREDOC.match(text, self.at)
        if here:
            self.at = here.end()
            line_end = text.find("\n", self.at)
            line = text[self.at : len(text) if line_end < 0 else line_end]
            before = text[text.rfind("\n", 0, here.start()) + 1 : here.start()]
            into = re.search(r">>?\s*[\"']?([^\s\"';&|<>()]+)", line) or re.search(
                r">>?\s*[\"']?([^\s\"';&|<>()]+)[\"']?\s*$", before
            )
            end = next(word for word in here.groups()[1:] if word is not None)
            self.waiting.append((end, bool(here[1]), len(self.parts), into[1] if into else None))
            return
        if text[self.at : self.at + 2] in ("<(", ">("):
            self.at += 2
            self.commands(")")
            return
        while self.at < len(text) and text[self.at] in "<>&|":
            self.at += 1
        while self.at < len(text) and text[self.at] in " \t":
            self.at += 1
        self.word()

    def heredocs(self):
        """the texts of the heredocs of the line that just ended"""
        for end, tabs, number, into in self.waiting:
            body = []
            while self.at < len(self.text):
                stop = self.text.find("\n", self.at)
                line = self.text[self.at : len(self.text) if stop < 0 else stop]
                self.at = len(self.text) if stop < 0 else stop + 1
                if (line.lstrip("\t") if tabs else line) == end:
                    break
                body.append(line)
            found = mark("\n".join(body))
            if into:
                self.written[os.path.normpath(into)] = found
            if number < len(self.parts) and self.parts[number]:
                self.parts[number].append(found)
        self.waiting = []

    def word(self):
        """one word, its quotes taken off; a command inside it is read as a part of its own"""
        text = self.text
        out = []
        quoted = False
        while self.at < len(text):
            char = text[self.at]
            if char == '"':
                quoted = not quoted
                self.at += 1
            elif char == "\\":
                if text[self.at + 1 : self.at + 2] != "\n":
                    out.append(text[self.at + 1 : self.at + 2])
                self.at += 2
            elif text.startswith("$((", self.at) or text.startswith("${", self.at):
                close = "))" if text[self.at + 1] == "(" else "}"
                end = text.find(close, self.at)
                end = len(text) if end < 0 else end + len(close)
                out.append(text[self.at : end])
                self.at = end
            elif char == "`" and self.close == "`":
                break
            elif char == "`" or text.startswith("$(", self.at):
                self.at += 1 if char == "`" else 2
                start = self.at
                self.commands("`" if char == "`" else ")")
                out.append(f"$({text[start : self.at - 1]})")
            elif quoted:
                out.append(char)
                self.at += 1
            elif char == "'":
                end = text.find("'", self.at + 1)
                end = len(text) if end < 0 else end
                out.append(text[self.at + 1 : end])
                self.at = end + 1
            elif char in " \t\r\n;&|<>()":
                break
            else:
                out.append(char)
                self.at += 1
        return "".join(out)


def bare(words):
    """a command's words without what stands in front of it; its own settings (`LEVELS=2 ./sim.sh`) stay first"""
    settings = []
    words = list(words)
    while words:
        if ASSIGNMENT.match(words[0]):
            settings.append(words.pop(0))
        elif words[0] in LEADS:
            lead = words.pop(0)
            if lead == "command" and words and words[0].startswith("-"):
                return []  # `command -v x` runs nothing
            while lead in ("timeout", "gtimeout", "nice", "caffeinate", "time", "env") and words:
                if not (words[0].startswith("-") or re.match(r"^[\d.]+[smhd]?$", words[0])):
                    break
                words.pop(0)
        else:
            return settings + [
                word if len(word) <= LONG_WORD and "\n" not in word else mark(word, "~") for word in words
            ]
    return []


def plain(words):
    """the command itself, without its settings"""
    return words[next((n for n, word in enumerate(words) if not ASSIGNMENT.match(word)), len(words)) :]


def program(words):
    return plain(words)[0].rsplit("/", 1)[-1]


def form(words):
    """a command as one line, the way the record keeps it: shlex.split gives the words again"""
    return " ".join(shlex.quote(word) for word in words)


class Shape:
    """what a command runs (`script`) and what it is given: settings and options by name, and the other words"""

    def __init__(self, words):
        self.options = {}
        self.others = []
        name = []
        rest = plain(words)
        for word in words[: len(words) - len(rest)]:
            key, _, value = word.partition("=")
            self.options[key + "="] = value
        key = None
        for word in rest:
            if word.startswith("-") and len(word) > 1 and not re.match(r"^-[\d.]+$", word):
                key, _, value = word.partition("=")
                self.options[key] = value
                if "=" in word:
                    key = None
            elif not name or (name[-1] in RUNNERS and not self.others):
                name.append(word if name else word.rsplit("/", 1)[-1] if "/bin/" in word else word)
                key = None
            elif key:
                self.options[key] = word
                key = None
            else:
                self.others.append(word)
        # `make test`, `./gradlew lint`, `./run.sh lint`: the word says what runs; a script file with more words has arguments
        a_file = bool(name) and "." in name[-1].rsplit("/", 1)[-1] and not name[-1].endswith("manage.py")
        if self.others and SUBCOMMAND.match(self.others[0]) and (len(self.others) == 1 or not a_file):
            name.append(self.others.pop(0))
        if any(MARKED.match(word) for word in rest):
            name = [form(rest)]  # its program came with the call, so another text is another program
        self.script = " ".join(name)


MARKED = re.compile(r"^#[0-9a-f]{12}$")
NUMBER = re.compile(r"^\d+(?:\.\d+)?$")


def smaller(new, old):
    """whether a value asks for clearly less than the slow run's: half the number, or something inside that folder"""
    if NUMBER.match(new) and NUMBER.match(old):
        return float(new) * 2 <= float(old)
    return new != old and bool(old) and new.startswith(old.rstrip("/") + "/")


def like(new, old):
    """whether a form not seen before asks for the same kind of run as an old one: the same script, as many words, no
    option or setting the old one lacks, no bare flag dropped, and nothing clearly smaller. Where it differs in one
    of these it may be the quick form (`--help`, `--level 1`, one file of a folder), so it is let through."""
    if new.script != old.script or len(new.others) != len(old.others):
        return False
    if any(name not in old.options for name in new.options):
        return False
    if any(not value and name not in new.options for name, value in old.options.items()):
        return False
    pairs = [(value, old.options[name]) for name, value in new.options.items()] + list(zip(new.others, old.others))
    return not any(smaller(*pair) or ("$" in pair[1] and pair[0] != pair[1]) for pair in pairs)


def is_wait(words):
    text = " ".join(plain(words))
    return program(words) in WAITERS or bool(WAITS.match(text))


def is_check(words):
    """a command that can be a check: not small, not a wait, not an install, download, deploy, git or gh"""
    return program(words) not in SMALL and not is_wait(words) and not NOT_A_CHECK.match(" ".join(plain(words)))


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


def aims(project):
    """the `aim_test` and `aim_run` seconds of the project's test/limits.txt"""
    found = {}
    try:
        text = (Path(project) / AIMS).read_text(encoding="utf-8")
    except OSError:
        return found
    for line in text.splitlines():
        words = line.split("#")[0].split()
        if len(words) == 2 and words[0] in ("aim_test", "aim_run"):
            with contextlib.suppress(ValueError):
                found[words[0]] = float(words[1])
    return found


def over_aims(project):
    """the lines about the test run test/results/last-times.tsv holds: each test over `aim_test`, then the run"""
    aim = aims(project)
    rows = (Path(project) / TIMES).read_text(encoding="utf-8").splitlines()
    if not aim or not rows:
        return []
    head = rows[0].lstrip("# ").split("\t") if rows[0].startswith("#") else []
    state = head[2].split(";")[0] if len(head) > 2 else "machine unknown"
    slow = []
    for row in rows:
        ms, _, _, name = (row.split("\t", 3) + ["", "", ""])[:4]
        if ms.isdigit() and int(ms) / 1000 > aim.get("aim_test", float("inf")):
            slow.append((int(ms) / 1000, name))
    slow.sort(reverse=True)
    lines = [
        f"test aim: `{name}` took {seconds:.1f} s, over its aim of {aim['aim_test']:g} s ({state})"
        for seconds, name in slow[:AIM_MOST]
    ]
    if len(slow) > AIM_MOST:
        lines.append(f"and {len(slow) - AIM_MOST} more")
    with contextlib.suppress(ValueError, IndexError):
        if head[3] == "all" and float(head[1]) > aim.get("aim_run", float("inf")):
            lines.append(
                f"test aim: the run took {float(head[1]):.1f} s, over its aim of {aim['aim_run']:g} s ({state})"
            )
    return [*lines, AIM_WHY] if lines else []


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

    def times_written(self):
        """when the project's last test run wrote its times, or 0"""
        try:
            return (Path(self.project) / TIMES).stat().st_mtime
        except OSError:
            return 0

    def new_times(self, took):
        """the aim lines of a test run that ended since the last look; a file from before this session says nothing"""
        written = self.times_written()
        seen = self.state.get("times_seen")
        self.state["times_seen"] = written
        if seen is None:  # no call of this session started under the hook yet: only a file this call wrote
            seen = time.time() - took - 1
        return over_aims(self.project) if written > seen else []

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

    def slow(self):
        """what is known of this project's commands. `alone`: a form and the seconds of its last run whose length is
        its own; `together`: the forms of long calls of which nobody can say which took the time. A file of the first
        version gave each line of a long call the whole call's time, so nothing in it is used."""
        known = read_json(self.scripts_file)
        if known.get("version") != 2:
            known = {"version": 2, "alone": {}, "together": []}
        return known

    def learn(self, seconds, call, ended_well):
        """what a call that ended tells about its commands"""
        known = self.slow()
        alone = known["alone"]
        checks = list(dict.fromkeys(form(part) for part in call.parts if is_check(part)))
        if seconds < LONG_S:  # each of its commands is quick; kept for a script that is in the record
            if not (ended_well and call.all_ran and seconds > 0):
                return
            scripts = {
                Shape(shlex.split(one)).script for one in [*alone, *(o for some in known["together"] for o in some)]
            }
            quick = [one for one in checks if Shape(shlex.split(one)).script in scripts]
            if not quick:
                return
            for one in quick:
                alone.pop(one, None)  # the newest stand last
                alone[one] = round(seconds, 1)
        else:
            others = [form(part) for part in call.parts if program(part) not in SMALL and not is_check(part)]
            suspects = [one for one in checks if alone.get(one, LONG_S) >= LONG_S]
            before = [one for one in suspects if one in alone]
            if len(before) == 1 and not call.loops:
                suspects = before  # it was slow before, so it is what took the time
            elif others or call.loops or len(suspects) != 1:
                suspects = list(dict.fromkeys([*(suspects or checks), *others, *([LOOP] if call.loops else [])]))
            if len(suspects) == 1:
                alone.pop(suspects[0], None)
                alone[suspects[0]] = round(seconds)
            elif suspects not in known["together"]:
                known["together"].append(suspects)
        known["alone"] = dict(list(alone.items())[-500:])
        known["together"] = known["together"][-100:]
        write_json(self.scripts_file, known)

    def expected(self, one, alone):
        """(seconds, whether from this form's own run) of the slow run this command will be, or None"""
        if one in alone:
            return (alone[one], True) if alone[one] >= LONG_S else None
        new = Shape(shlex.split(one))
        runs = [seconds for old, seconds in alone.items() if like(new, Shape(shlex.split(old)))]
        long_runs = [seconds for seconds in runs if seconds >= LONG_S]
        return (max(long_runs), False) if len(long_runs) * 2 > len(runs) else None

    def count(self, seconds, command, ended_well=False):
        """a call that ended after `seconds`: the clock line when it was a long command that counts, else None"""
        call = Call(command)
        asked = user_asked(command, self.plan)
        if not asked and any(is_check(part) for part in call.parts):
            self.learn(seconds, call, ended_well)
        elif seconds >= LONG_S:
            self.note(seconds, command, "not counted")
            return None
        if seconds < LONG_S:
            return None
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
            took = ended - float(run.get("start") or ended)
            line = self.count(took, run.get("command"), ended_well=over[1] == b"0")
            if line:
                lines.append(line.replace("that command", "the background run `" + str(run.get("command"))[:80] + "`"))
        return lines

    def refusal(self, command):
        """why this call does not start, or None"""
        if self.state["used"] < self.most or user_asked(command, self.plan):
            return None
        call = Call(command)
        known = self.slow()
        alone = known["alone"]
        checks = list(dict.fromkeys(form(part) for part in call.parts if is_check(part)))
        for one in checks:
            found = self.expected(one, alone)
            if found:
                took, own = found
                if own:
                    return self.refuse(command, took, f"`{one[:120]}` took {took:.0f} s")
                name = Shape(shlex.split(one)).script
                return self.refuse(command, took, f"`{name[:120]}` took up to {took:.0f} s with other arguments")
        here = {form(part) for part in call.parts} | ({LOOP} if call.loops else set())
        for some in known["together"]:
            left = {one for one in some if alone.get(one, LONG_S) >= LONG_S}
            if left & set(checks) and left <= here:
                names = ", ".join(f"`{one[:60]}`" for one in some if one in left and one != LOOP)
                return self.refuse(command, LONG_S, f"this same call ({names}) took {LONG_S:.0f} s or more")
        return None

    def refuse(self, command, took, what):
        self.note(took, command, "refused")
        return (
            f"check allowance: not run, and nothing in this command ran (an edit chained in it included). "
            f"{what} earlier in this project, and {figures(self.state['used'], self.most)}. {NEXT_STEP}"
        )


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
    now.state.setdefault("times_seen", now.times_written())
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
            ms = data.get("duration_ms")
            lines += now.new_times(float(ms) / 1000 if isinstance(ms, (int, float)) else 0.0)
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
