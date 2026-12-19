"""One headless judge session: each message is sent after the last one is answered."""

import json
import os
import re
import subprocess
import threading

from judged_loop.files import one_line
from judged_loop.messages import message, text_block

STEP_TIMEOUT = 900  # seconds a judge may take for one reply
END_TIMEOUT = 120  # seconds a session may take to end after its last reply
# A judge has no tools and no session file, and stops at 6 dollars or 40 turns (the usage guard needs both caps).
CLAUDE = [
    "claude",
    "-p",
    *("--input-format", "stream-json"),
    *("--output-format", "stream-json"),
    "--verbose",
    *("--model", "opus"),
    *("--effort", "medium"),
    *("--max-budget-usd", "6"),
    *("--max-turns", "40"),
    *("--tools", ""),
    "--strict-mcp-config",
    "--disable-slash-commands",
    "--no-session-persistence",
]


class SessionError(Exception):
    """The session died or answered with an error; another start may go better."""


class UsageLimit(Exception):
    """The account's usage limit stopped a session: starting it again cannot help."""


class Session:
    """A running `claude` in the folder `cwd`; what it prints is kept in `log_dir` under the attempt's number."""

    def __init__(self, who, cwd, log_dir, attempt):
        self.who = who
        self.log_dir = log_dir
        self.attempt = attempt
        self.cost = 0.0

        os.makedirs(cwd, exist_ok=True)
        os.makedirs(log_dir, exist_ok=True)
        with open(os.path.join(log_dir, f"stderr-{attempt}.txt"), "w", encoding="utf-8") as errors:
            try:
                self.process = subprocess.Popen(
                    CLAUDE,
                    cwd=cwd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=errors,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                )
            except OSError as e:
                raise SessionError(f"claude could not be started: {e}") from e
        events = os.path.join(log_dir, f"events-{attempt}.jsonl")
        self.events = open(events, "w", encoding="utf-8")  # noqa: SIM115 (__exit__ closes it)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.process.poll() is None:
            self.process.kill()
            self.process.wait()
        self.events.close()

    def ask(self, name, content):
        """Send one message and return the reply, which is also kept as reply-<attempt>-<name>.txt."""
        timer = threading.Timer(STEP_TIMEOUT, self.process.kill)
        timer.start()
        try:
            try:
                self.process.stdin.write(message(content) + "\n")
                self.process.stdin.flush()
            except OSError as e:
                raise SessionError(f"{self.who} ended before {name}") from e
            result = self.next_result(name)
        finally:
            timer.cancel()
        self.cost = result.get("total_cost_usd") or self.cost
        reply = result.get("result") or ""
        if result.get("is_error"):
            self.raise_error(name, result, reply)
        with open(os.path.join(self.log_dir, f"reply-{self.attempt}-{name}.txt"), "w", encoding="utf-8") as f:
            f.write(reply)
        return reply

    def next_result(self, name):
        for line in self.process.stdout:
            self.events.write(line)
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(event, dict) and event.get("type") == "result":
                return event
        raise SessionError(f"{self.who} ended before answering {name}")

    def raise_error(self, name, result, reply):
        why = f"{result.get('terminal_reason') or result.get('subtype')}: {one_line(reply)[:120]}"
        if re.search(r"hit your .*limit|usage limit", reply, re.IGNORECASE):
            raise UsageLimit(f"{self.who} stopped at {name}: {why}")
        raise SessionError(f"{self.who} error at {name}: {why}")

    def finish(self):
        """Let the session end by itself."""
        self.process.stdin.close()
        try:
            self.process.wait(timeout=END_TIMEOUT)
        except subprocess.TimeoutExpired:
            self.process.kill()


def converse(session, turns, retry_text):
    """The parsed reply to each turn (name, content, parse). A reply that cannot be read is asked for once more; a
    second one like it ends the conversation with an `error` record."""
    replies = []
    for name, content, parse in turns:
        reply = parse(session.ask(name, content))
        if isinstance(reply, str):
            why = reply
            reply = parse(session.ask(f"{name}-retry", [text_block(retry_text.replace("{WHY}", why))]))
            if isinstance(reply, str):
                replies.append({"name": name, "error": f"{why}; again: {reply}"})
                break
        replies.append({**reply, "name": name})
    session.finish()
    return replies


def no_session():
    """The record of a conversation that nothing has been started for."""
    return {"launches": 0, "cost": 0.0, "turns": [], "error": None}


def launch(who, cwd, turns, retry_text, log_dir):
    """A conversation, started once more when its session dies: {launches, cost, turns, error}."""
    record = no_session()
    for attempt in (1, 2):
        record["launches"] += 1
        session = None
        try:
            with Session(who, cwd, log_dir, attempt) as session:
                record["turns"] = converse(session, turns, retry_text)
        except UsageLimit as e:
            record["error"] = f"usage limit: {e}"
            return record
        except SessionError as e:
            record["error"] = f"attempt {attempt}: {e}"
            continue
        finally:
            if session:
                record["cost"] += session.cost
        last = record["turns"][-1]
        record["error"] = f"{last['name']}: {last['error']}" if "error" in last else None
        return record
    return record
