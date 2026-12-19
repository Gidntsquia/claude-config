"""The time of a run, read from its words: "at 9pm", "in 2 hours", "after window", "1 hr before window", "tomorrow 9am".

TimePhrases.read(i) reads a phrase that opens at word i and returns how many words it took, 0 for none. What looks
like a time and is none goes on the `unsure` list, which the caller asks the user about.
"""

from typing import NamedTuple

from clock import fmt_short
from time_words import at_clock, clock_epoch, read_clock, read_span, weekday_offset

WINDOW_WORDS = ("after", "next", "when", "the", "window", "reset", "resets", "ends", "usage")
DAY_PARTS = {"evening": 19, "afternoon": 15, "morning": 9}


class Day(NamedTuple):
    """`tomorrow`, `tonight`, `this evening`, `next monday`: the hour is the one meant when no clock follows"""

    offset: int
    hour: "int | None"
    evening: bool = False


class Reading(NamedTuple):
    """A phrase of n words: when it is and its words, with a note on how it was read; or what is unsure about it"""

    n: int
    ts: "float | None" = None
    text: str = ""
    note: str = ""
    unsure: str = ""


class TimePhrases:
    def __init__(self, tokens, now, unsure, names_value):
        self.words = [word for word, _ in tokens]
        self.quoted = [quoted for _, quoted in tokens]
        self.now = now
        self.unsure = unsure
        self.names_value = names_value  # does a word name a model or an effort?
        self.at = None
        self.at_text = ""
        self.kind = ""  # clock | delay | window | relwin (so long before or after the window's reset)
        self.offset = 0  # relwin: seconds added to the reset, which is asked for later
        self.note = ""  # how the time was read, when its words alone do not say ("1 hr before window")
        self.until = None
        self.until_text = ""

    def plain(self, i):
        """The word at i in lower case, or "" when there is none or it is quoted."""
        return self.words[i].lower() if i < len(self.words) and not self.quoted[i] else ""

    def text(self, start, end):
        return " ".join(self.words[start:end])

    def set_at(self, ts, text, kind, note=""):
        """Take this as the run's time; a second one is asked about."""
        if self.at is not None:
            self.unsure.append(text)
            return False
        self.at, self.at_text, self.kind, self.note = ts, text, kind, note
        return True

    def read(self, i):
        n = self.read_day(i) or self.read_relative(i) or self.read_window(i)
        if n or self.plain(i) != "at":
            return n
        n = self.read_at(i + 1)
        if n:
            return 1 + n
        if not self.plain(i + 1):
            self.unsure.append("at")
            return 1
        if self.names_value(self.plain(i + 1)):  # "on opus at max effort": this `at` is a filler word
            return 1
        self.unsure.append(self.text(i, i + 2))
        return 2

    def read_flag(self, flag, i):
        """The value of --at, --in or --after, which starts at word i."""
        if i >= len(self.words):
            return 0
        if flag == "--after":
            n = self.count_while(i, ("the", "window", "reset", "resets", "next", "ends"))
            if n and self.words[i].lower() not in ("resets", "ends"):
                self.set_at(-1, f"after {self.text(i, i + n)}", "window")
                return n
        elif flag == "--in":
            n = self.read_delay(i)
            if n:
                return n
        elif self.words[i].lower() in ("window", "after", "next", "when"):
            return self.read(i)
        else:
            n = self.read_at(i)
            if n:
                return n
        self.unsure.append(f"{flag} {self.words[i]}")
        return 1

    def count_while(self, i, words):
        """How many of the next four words, from i on, are among <words>."""
        n = 0
        while n < 4 and i + n < len(self.words) and self.words[i + n].lower() in words:
            n += 1
        return n

    def read_delay(self, i, lead="in"):
        seconds, n = read_span(self.words, i)
        if n:
            self.set_at(self.now + seconds, f"{lead} {self.text(i, i + n)}", "delay")
        return n

    def read_at(self, i):
        """What follows `at`: a window phrase, a day, a clock, or a delay."""
        if i >= len(self.words):
            return 0
        if self.words[i].lower() in ("window", "after", "next", "when"):
            return self.read(i)
        n = self.read_day(i, "at ")
        if n:
            return n
        ts, n = read_clock(self.words, i, self.now)
        if n:
            self.set_at(ts, f"at {self.text(i, i + n)}", "clock")
            return n
        return self.read_delay(i)

    def read_window(self, i):
        """window | after/next/when [the] window [resets|ends] | the window ..."""
        if self.plain(i) == "window":
            self.set_at(-1, "window", "window")
            return 1
        if self.plain(i) not in ("after", "next", "when") and (self.plain(i), self.plain(i + 1)) != ("the", "window"):
            return 0
        words = [word.lower() for word in self.words[i : i + self.count_while(i, WINDOW_WORDS)]]
        for n, word in enumerate(words, 1):
            if word in ("window", "reset", "resets", "ends") and words[n : n + 1] not in (
                ["resets"],
                ["ends"],
                ["reset"],
            ):
                words = words[:n]
                break
        if not {"window", "reset", "resets"}.intersection(words):
            return 0
        self.set_at(-1, self.text(i, i + len(words)), "window")
        return len(words)

    def read_day(self, i, prefix=""):
        """tomorrow [at] <clock>, <clock> tomorrow, tonight, this evening, monday 9am, noon; prefix: the `at ` before
        it."""
        found = self.day_phrase(i)
        if not found:
            return 0
        if found.unsure:
            self.unsure.append(found.unsure)
        else:
            text = prefix + found.text
            self.set_at(found.ts, text, "clock", f"{text}, {found.note}" if found.note else "")
        return found.n

    def day_word(self, i):
        """(Day, how many words name it) at word i, or (None, 0)."""
        word = self.plain(i)
        if word == "tomorrow":
            return Day(1, 9), 1
        if word == "tonight":
            return Day(0, 19, evening=True), 1
        if word == "today":
            return Day(0, None), 1
        if word == "this" and self.plain(i + 1) in DAY_PARTS:
            part = self.plain(i + 1)
            return Day(0, DAY_PARTS[part], evening=part != "morning"), 2
        n = 2 if word == "next" else 1
        offset = weekday_offset(self.plain(i + n - 1), self.now)
        return (None, 0) if offset is None else (Day(offset, 9), n)

    def day_phrase(self, i):
        """The Reading of a day phrase at word i, or None."""
        day, n = self.day_word(i)
        if not day:
            _, n = read_clock(self.words, i, self.now)
            if not n or (self.plain(i + n) != "tomorrow" and self.plain(i) not in ("noon", "midnight")):
                return None
            clock = self.text(i, i + n)
            tomorrow = self.plain(i + n) == "tomorrow"
            n += tomorrow
            return Reading(n, clock_epoch(clock, self.now, day=1 if tomorrow else None), self.text(i, i + n))
        k = i + n
        after_at = self.plain(k) == "at"
        ts, n = read_clock(self.words, k + after_at, self.now, day.offset, day.hour if day.evening else 0)
        if after_at and not n:
            return Reading(k + 2 - i, unsure=self.text(i, k + 2))
        k += after_at + n
        note = ""
        if not n:
            if day.hour is None:
                return Reading(k - i, unsure=self.text(i, k))
            ts = at_clock(self.now, day.offset, day.hour)
            note = f"default {fmt_short(ts)}"
        if ts <= self.now:
            return Reading(k - i, unsure=f"{self.text(i, k)} (already past)")
        return Reading(k - i, ts, self.text(i, k), note)

    def read_relative(self, i):
        """<span> before|after [the] [current] window [ends|resets], or before|after a clock or a day."""
        seconds, n = read_span(self.words, i)
        side = self.plain(i + n)
        if not n or side not in ("before", "after"):
            return 0
        span = f"{self.text(i, i + n)} {side}"
        seconds = -seconds if side == "before" else seconds
        start = i + n + 1
        return self.relative_to_window(i, start, seconds, span) or self.relative_to_clock(i, start, seconds, span)

    def relative_to_window(self, i, k, seconds, span):
        while self.plain(k) in ("the", "current", "usage", "my", "this"):
            k += 1
        if self.plain(k) not in ("window", "reset"):
            return 0
        k += 1
        while self.plain(k) in ("ends", "resets", "reset", "end"):
            k += 1
        if self.set_at(-1, self.text(i, k), "relwin", f"{span} window"):
            self.offset = seconds
        return k - i

    def relative_to_clock(self, i, k, seconds, span):
        anchor = None
        if self.plain(k) in ("noon", "midnight", "tomorrow", "tonight"):
            anchor = self.day_phrase(k)
        else:
            ts, n = read_clock(self.words, k, self.now)
            if n:
                anchor = Reading(n, ts)
        if anchor and anchor.unsure:
            self.unsure.append(anchor.unsure)
        if not anchor or anchor.unsure:
            self.unsure.append(self.text(i, k + 1))
            return k + 1 - i
        text = self.text(i, k + anchor.n)
        if anchor.ts + seconds <= self.now:
            self.unsure.append(f"{text} (already past)")
        else:
            self.set_at(anchor.ts + seconds, text, "clock", f"{span} {fmt_short(anchor.ts)}")
        return k + anchor.n - i

    def read_until(self, i):
        """The words from `until` at i on: the run is skipped when the window resets later than this clock."""
        ts, n = read_clock(self.words, i + 1, self.now)
        if n and self.until is None:
            self.until, self.until_text = ts, f"until {self.text(i + 1, i + 1 + n)}"
            return 1 + n
        self.unsure.append(f"until {self.text(i + 1, i + 1 + n)}" if n else self.text(i, i + 2))
        return 1 + (n or 1)

    def drop_until(self):
        """`until` says something about a window run only; on any other it is asked about."""
        if self.until is not None and self.kind != "window":
            self.unsure.append(self.until_text)
            self.until, self.until_text = None, ""
