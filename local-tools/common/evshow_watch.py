#!/usr/bin/env python3
"""Follows one session's transcript until the user answers an AskUserQuestion, then runs `evshow.sh fired <answer time>`.
usage: evshow_watch.py <transcript> <first|next|last> <state folder>
  first   only the answer "Yes" counts; next: any answer does; last: ends when the question is asked, only to log its time
evshow.sh starts it with TZ set to US Eastern; times are written as HH:MM:SS.mmm. Files it writes in the state folder: log and
history (lines), question-ts and answer (a time each)."""

import datetime
import json
import os
import re
import subprocess
import sys
import time

IDLE_LIMIT_S = 3600
CLOCK = "%H:%M:%S.%f"


def clock_time(timestamp):
    """a transcript's UTC timestamp as the local clock shows it"""
    six_digits = re.sub(r"\.(\d{1,6})\d*", lambda match: "." + match.group(1).ljust(6, "0"), timestamp)
    moment = datetime.datetime.fromisoformat(six_digits.replace("Z", "+00:00"))
    return moment.astimezone().strftime(CLOCK)[:12]


def seconds_between(start, end):
    """from one clock time to another, the short way round midnight"""
    span = datetime.datetime.strptime(end, CLOCK) - datetime.datetime.strptime(start, CLOCK)
    return (span.total_seconds() + 43200) % 86400 - 43200


def lines_written_later(path, start):
    """every line added to the file after byte `start`; ends after an hour with nothing new"""
    position, unfinished, last_change = start, b"", time.time()
    while time.time() - last_change <= IDLE_LIMIT_S:
        try:
            size = os.path.getsize(path)
        except FileNotFoundError:  # between two names while Claude Code rewrites it
            time.sleep(0.2)
            continue
        if size <= position:
            time.sleep(0.05)
            continue
        last_change = time.time()
        with open(path, "rb") as file:
            file.seek(position)
            unfinished += file.read(size - position)
        position = size
        *lines, unfinished = unfinished.split(b"\n")
        yield from lines


def content_blocks(line):
    """(timestamp, block) for each content block of one transcript line"""
    try:
        entry = json.loads(line)
    except ValueError:
        return
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, list):
        for block in content:
            yield entry.get("timestamp", ""), block


def answer_text(block):
    content = block.get("content")
    if isinstance(content, list):
        return " ".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content)


class Watcher:
    def __init__(self, mode, state):
        self.mode = mode
        self.state = state
        self.questions = set()

    def write(self, name, text):
        with open(os.path.join(self.state, name), "w", encoding="utf-8") as file:
            file.write(text)

    def add_line(self, name, line):
        with open(os.path.join(self.state, name), "a", encoding="utf-8") as file:
            file.write(line + "\n")

    def last_shown(self):
        path = os.path.join(self.state, "last-shown")
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as file:
            return file.read().strip()

    def question_asked(self, block, timestamp):
        """The transcript gets the question together with its answer, so this is too late for a picture of the open question
        (evshow.sh's gateloop takes those); it only notes when the question appeared in the terminal."""
        self.questions.add(block.get("id"))
        asked = clock_time(timestamp)
        self.write("question-ts", asked)
        shown = self.last_shown()
        if shown:
            wait = f"shown -> question {seconds_between(shown[:12], asked):.2f} s"
            self.add_line("log", f"question emitted {asked} ET; previous item shown-at {shown}; {wait}")
            self.add_line("history", f"question emitted {asked} ET ({wait})")
        else:
            for name in ("log", "history"):
                self.add_line(name, f"question emitted {asked} ET (readiness question)")

    def answered(self, block, timestamp):
        """runs the armed show; False when the answer is not the one waited for"""
        answer = answer_text(block)
        if self.mode == "first" and '="Yes"' not in answer:
            self.add_line("log", f"watcher: answer was not Yes ({answer[:80]!r}), waiting")
            return False
        moment = clock_time(timestamp)
        self.write("answer", moment)
        now = datetime.datetime.now().strftime(CLOCK)[:12]
        self.add_line("log", f"watcher: answer seen {moment} (detected {now})")
        tools = os.environ.get("EVSHOW_TOOLS") or os.path.expanduser("~/.claude/local-tools")
        environment = {**os.environ, "EVSHOW_STATE": self.state}
        subprocess.run([os.path.join(tools, "evshow.sh"), "fired", moment], env=environment, check=False)
        return True

    def follow(self, transcript):
        start = os.path.getsize(
            transcript
        )  # before the log says it follows: a question written right after that is read
        self.add_line("log", f"watcher: following {os.path.basename(transcript)} for the {self.mode} answer")
        for line in lines_written_later(transcript, start):
            for timestamp, block in content_blocks(line):
                if block.get("type") == "tool_use" and block.get("name") == "AskUserQuestion":
                    self.question_asked(block, timestamp)
                    if self.mode == "last":
                        return
                is_answer = block.get("type") == "tool_result" and block.get("tool_use_id") in self.questions
                if is_answer and self.answered(block, timestamp):
                    return
        self.add_line("log", "watcher: idle 1 h, exiting")


def main():
    transcript, mode, state = sys.argv[1:4]
    watcher = Watcher(mode, state)
    if not os.path.exists(transcript):
        watcher.add_line("log", f"watcher: transcript {transcript} does not exist")
        return 1
    watcher.follow(transcript)
    return 0


if __name__ == "__main__":
    sys.exit(main())
