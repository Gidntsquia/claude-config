"""What a /run-agent line asks for, read word by word: agent, prompt, folder, flags, window and time.

A word that fits nowhere goes on `unsure`, which the caller asks the user about; a typo put right goes on `corrections`.
"""

import os
import re

from clock import now_ts
from time_phrases import TimePhrases
from time_words import CLOCK_RE, SPAN_RE
from words import EFFORTS, KNOWN, MODEL_ID_RE, MODELS, accepted, nearest, tokenize

SKIP_PERMISSIONS = "--dangerously-skip-permissions"
NO_VALUE_FLAGS = {"--continue", "-c", SKIP_PERMISSIONS, "--verbose", "--debug", "--print", "-p"}
# Both targets open a new tmux window, so "new window split" is no conflict.
TARGETS = {"split": "split", "pane": "split", "window": "window", "tab": "window"}
TARGET_FLAGS = {"--split": "split", "--new-pane": "split", "--new-window": "window", "--tab": "window"}


class Request:
    def __init__(self, raw, agents):
        self.agents = agents
        self.known = KNOWN.union(agents)
        self.agent = ""
        self.prompt = None
        self.dirs = []
        self.folder_next = False  # the next word is a folder: `in <dir>`, --cwd
        self.flags = []
        self.confirm = 0
        self.dry = 0
        self.target = ""  # "" replaces this pane; "split" and "window" open a new one
        self.target_ignored = False
        self.corrections = []
        self.unsure = []
        self.ignored = []  # (kind, value): a model or effort claude would refuse
        tokens = tokenize(raw)
        self.words = [word for word, _ in tokens]
        self.quoted = [quoted for _, quoted in tokens]
        self.time = TimePhrases(tokens, now_ts(), self.unsure, self.names_value)
        self.read()

    def read(self):
        i = 0
        while i < len(self.words):
            i += self.take(i)
        if self.folder_next:
            self.unsure.append("in")
        self.time.drop_until()

    def plain(self, i):
        """The word at i in lower case, or "" when there is none or it is quoted."""
        return self.words[i].lower() if i < len(self.words) and not self.quoted[i] else ""

    def take(self, i):
        """Read what stands at word i; returns how many words that was."""
        word = self.words[i]
        if self.folder_next:
            self.dirs.append(word)
            self.folder_next = False
            return 1
        if self.quoted[i]:
            return self.take_quoted(word)
        if word == ".":
            self.prompt = "." if self.prompt is None else self.prompt
            return 1
        if word.lower() == "claude" and not self.agent:
            return 1
        if word.startswith("-"):
            return self.take_flag(i)
        return (
            self.take_model_id(i)
            or self.take_effort_before(i)
            or self.take_target(i)
            or self.time.read(i)
            or self.take_until(i)
            or self.take_path(i)
            or self.take_known(i)
        )

    def ask(self, word):
        self.unsure.append(word)
        return 1

    def take_quoted(self, text):
        if self.prompt is not None:
            return self.ask(text)
        self.prompt = text
        return 1

    # ---- words and what they are a typo of

    def note_correction(self, typed, word):
        note = f"{typed} -> {word}"
        if word != typed.lower() and note not in self.corrections:
            self.corrections.append(note)

    def correct(self, typed, pool=None):
        """The known word <typed> stands for, a typo noted as corrected; None when it is none."""
        word = nearest(typed, self.known if pool is None else pool)
        if word:
            self.note_correction(typed, word)
        return word

    def names_value(self, word):
        """Does the word name a model or an effort?"""
        return bool(MODEL_ID_RE.match(word.lower())) or nearest(word, self.known) in MODELS + EFFORTS

    def may_be_value(self, word):
        """After `model` or `effort`: is this its value, even one claude refuses, and no word of another kind?"""
        if self.names_value(word):
            return True
        other = word.startswith(("-", "~")) or "/" in word or CLOCK_RE.match(word) or SPAN_RE.match(word)
        return not other and nearest(word, self.known) is None

    def set_value(self, kind, typed):
        """--model or --effort; a value claude would refuse is not passed, and the run starts on the default."""
        value = accepted(kind, typed)
        if value is None:
            self.ignored.append((kind, typed))
            return
        self.note_correction(typed, value)
        self.flags += [f"--{kind}", value]

    def set_target(self, target):
        if os.environ.get("RUN_AGENT_IGNORE_TARGET"):  # an agent session asks: its run replaces its own pane
            self.target_ignored = True
        else:
            self.target = self.target or target

    # ---- flags

    def take_flag(self, i):
        flag, following = self.words[i].lower(), self.plain(i + 1)
        if flag == "--":  # `<words> -- --model opus`, from the MCP tool: flags follow
            return 1
        if flag == "--agent" and i + 1 < len(self.words):
            self.agent = self.correct(self.words[i + 1], self.agents) or self.words[i + 1]
            return 2
        if flag == "--cwd" or self.words[i] == "-C":
            self.folder_next = True
            return 1
        if flag in ("--model", "-m", "--effort"):
            if not following:
                return self.ask(self.words[i])
            self.set_value("effort" if flag == "--effort" else "model", self.words[i + 1])
            return 2
        if flag in ("--at", "--in", "--after"):
            n = self.time.read_flag(flag, i + 1)
            return 1 + n if n else self.ask(self.words[i])
        if flag == "--until":
            return self.time.read_until(i)
        return self.take_plain_flag(flag) or self.pass_flag(i, flag, following)

    def take_plain_flag(self, flag):
        """A flag of run-agent's own that has no value."""
        if flag == "--confirm":
            self.confirm = 1
        elif flag in ("--dry-run", "--dry"):
            self.dry = 1
        elif flag in TARGET_FLAGS:
            self.set_target(TARGET_FLAGS[flag])
        elif flag == "--yolo":
            self.flags.append(SKIP_PERMISSIONS)
        else:
            return 0
        return 1

    def pass_flag(self, i, flag, following):
        """A flag of claude's, with the next word as its value unless that is a word of run-agent's."""
        if flag in ("--resume", "--continue", "-c") and (
            not following or following[0] == "-" or following in self.known
        ):
            self.flags.append("--continue")
            return 1
        flag = "--name" if flag == "-n" else flag
        last = i + 1 >= len(self.words)
        if flag in NO_VALUE_FLAGS or last or following.startswith("-") or following in self.known:
            self.flags.append(flag)
            return 1
        self.flags += [flag, self.words[i + 1]]
        return 2

    # ---- words, in the order take() asks

    def take_model_id(self, i):
        if not MODEL_ID_RE.match(self.plain(i)) or self.plain(i) in self.agents:
            return 0
        self.set_value("model", self.words[i])
        return 1

    def take_effort_before(self, i):
        """`extreme effort`: an unknown word before `effort` is an effort claude refuses, not a second agent"""
        word = self.plain(i)
        other = not self.agent or re.search(r"[\d/]|^~", word) or nearest(word, self.known)
        if other or not self.plain(i + 1) or not self.correct(self.words[i + 1], ["effort"]):
            return 0
        self.set_value("effort", self.words[i])
        return 2

    def take_target(self, i):
        """split | pane | window | tab, each with or without `new`. A bare `window` is this one; the usage window needs
        after, next, when or the before it."""
        word, following = nearest(self.words[i], self.known), self.plain(i + 1)
        new = word == "new"
        if not new and word not in TARGETS:
            return 0
        self.note_correction(self.words[i], word)
        target = following if new else word
        if target not in TARGETS or (new and target == "split"):
            return 0
        self.set_target(TARGETS[target])
        return 2 if new else 1

    def take_until(self, i):
        return self.time.read_until(i) if self.plain(i) == "until" else 0

    def take_path(self, i):
        if "/" not in self.words[i] and not self.words[i].startswith("~"):
            return 0
        self.dirs.append(self.words[i])
        return 1

    def take_known(self, i):
        typed = self.words[i]
        word = self.correct(typed)
        if word is None and not self.agent and not re.search(r"\d", typed):
            self.agent = typed  # no agent of this name: run-agent.sh says so
            return 1
        if word in self.agents and not self.agent and word not in READERS:
            self.agent = word
            return 1
        return READERS[word](self, i) if word in READERS else self.ask(typed)

    def take_in(self, i):
        """in <span> | in <folder>"""
        if not self.plain(i + 1):
            return self.ask(self.words[i])
        n = self.time.read_delay(i + 1, self.words[i])
        self.folder_next = not n
        return 1 + n

    def take_with(self, i):
        """using | with | on <model>"""
        if not self.plain(i + 1) or not accepted("model", self.words[i + 1]):
            return self.ask(self.words[i])
        self.set_value("model", self.words[i + 1])
        return 2

    def take_model(self, i):
        if not self.plain(i + 1) or not self.may_be_value(self.plain(i + 1)):
            return self.ask(self.words[i])
        self.set_value("model", self.words[i + 1])
        return 2

    def take_effort(self, i):
        word = self.plain(i + 1)
        is_model = MODEL_ID_RE.match(word) or nearest(word, self.known) in MODELS
        if not word or is_model or not self.may_be_value(word):
            return self.ask(self.words[i])
        self.set_value("effort", self.words[i + 1])
        return 2

    def take_model_name(self, i):
        self.set_value("model", nearest(self.words[i], self.known))
        return 1

    def take_effort_name(self, i):
        self.set_value("effort", nearest(self.words[i], self.known))
        return 2 if self.plain(i + 1) and self.correct(self.words[i + 1], ["effort"]) else 1

    def take_skip(self, i):
        """permissions skipped | skip permissions"""
        if self.plain(i + 1) not in ("skipped", "permissions"):
            return self.ask(self.words[i])
        self.flags.append(SKIP_PERMISSIONS)
        return 2

    def take_yolo(self, _):
        self.flags.append(SKIP_PERMISSIONS)
        return 1

    def take_continue(self, _):
        self.flags.append("--continue")
        return 1

    def take_confirm(self, _):
        self.confirm = 1
        return 1

    def take_no(self, i):
        """`no confirm` means nothing here: both words are asked about."""
        self.ask(self.words[i])
        return 1 + (self.ask(self.words[i + 1]) if self.plain(i + 1) == "confirm" else 0)

    def take_now(self, _):
        return 1

    def take_dry(self, i):
        self.dry = 1
        return 2 if self.plain(i + 1) == "run" else 1


READERS = {
    "in": Request.take_in,
    **dict.fromkeys(("using", "with", "on"), Request.take_with),
    "model": Request.take_model,
    "effort": Request.take_effort,
    **dict.fromkeys(MODELS, Request.take_model_name),
    **dict.fromkeys(EFFORTS, Request.take_effort_name),
    "yolo": Request.take_yolo,
    **dict.fromkeys(("permissions", "skip"), Request.take_skip),
    **dict.fromkeys(("resume", "continue"), Request.take_continue),
    "confirm": Request.take_confirm,
    "no": Request.take_no,
    "now": Request.take_now,
    "dry": Request.take_dry,
}
