"""What a session's transcript says about it: who ran it, how, and whether it was cut in the middle of a turn."""

import json
import re
from dataclasses import dataclass

CONVERSATION = {"user", "assistant", "system"}
THINKING = {"thinking", "redacted_thinking"}


def content_of(entry):
    return (entry.get("message") or {}).get("content")


def part_types(entry):
    content = content_of(entry)
    return {part.get("type") for part in content if isinstance(part, dict)} if isinstance(content, list) else set()


def prompt_text(entry):
    """What the user typed, or None for an entry that is something else."""
    content = content_of(entry)
    return content if entry.get("type") == "user" and isinstance(content, str) else None


def is_exit(prompt):
    return any(f"<command-name>/{word}</command-name>" in prompt for word in ("exit", "quit"))


@dataclass
class Transcript:
    cwd: str = ""  # the first one: where the session was started
    agent: str = ""
    model: str = ""
    mode: str = ""
    name: str = ""
    entrypoint: str = ""
    first_command: str = ""
    replies: int = 0
    closed: bool = False  # the last prompt was /exit or /quit
    _prompted: bool = False
    _last: dict = None  # the last user, assistant or system entry

    def add(self, entry):
        kind = entry.get("type")
        self.cwd = self.cwd or entry.get("cwd") or ""
        self.entrypoint = self.entrypoint or entry.get("entrypoint") or ""
        if kind == "agent-setting":
            self.agent = entry.get("agentSetting") or ""
        elif kind == "agent-name":
            self.name = entry.get("agentName") or self.name
        elif kind == "permission-mode":
            self.mode = entry.get("permissionMode") or ""
        elif kind == "assistant":
            self._add_reply(entry)
        if kind in CONVERSATION:
            self._last = entry
        if kind == "user":
            self._add_prompt(prompt_text(entry))

    def _add_reply(self, entry):
        self.closed = False
        model = (entry.get("message") or {}).get("model")
        if model and model != "<synthetic>":
            self.model = model
            self.replies += 1

    def _add_prompt(self, prompt):
        """`prompt` is None for a tool result."""
        if prompt is not None and is_exit(prompt):
            self.closed = True
        elif prompt is None or not prompt.lstrip().startswith("<local-command-"):
            self.closed = False  # the session went on after the /exit: it was resumed
        not_a_first_prompt = ("<local-command-", "<command-name>/clear<")
        if prompt is not None and not self._prompted and not prompt.lstrip().startswith(not_a_first_prompt):
            self._prompted = True
            command = re.search(r"<command-name>(/[^<]+)</command-name>", prompt)
            self.first_command = command.group(1) if command else ""

    @property
    def midtask(self):
        """The turn was not over: a tool call, a tool result, only thinking, or a turn that died while retrying."""
        if self._last is None:
            return False
        kind, parts = self._last.get("type"), part_types(self._last)
        if kind == "assistant":
            return "tool_use" in parts or bool(parts and parts <= THINKING)
        if kind == "user":
            return "tool_result" in parts
        return self._last.get("subtype") == "api_error"


def entries(path):
    """The entries of a transcript. A stop can cut its last line in half; such a line is passed over."""
    with open(path, encoding="utf-8", errors="replace") as lines:
        for line in lines:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if isinstance(entry, dict):
                yield entry


def read_transcript(path):
    transcript = Transcript()
    for entry in entries(path):
        transcript.add(entry)
    return transcript


def started_in(path):
    """The folder a session was started in, without reading the whole transcript."""
    return next((entry["cwd"] for entry in entries(path) if entry.get("cwd")), "")
