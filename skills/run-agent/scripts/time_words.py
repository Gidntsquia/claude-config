"""Clocks, spans and weekdays in a list of words, and which words can be part of a time at all."""

import re
from datetime import timedelta

from clock import local

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
WEEKDAY_SHORT = {"mon": 0, "tue": 1, "tues": 1, "wed": 2, "thu": 3, "thur": 3, "thurs": 3, "fri": 4, "sat": 5, "sun": 6}
NUMBER_WORDS = {
    "half": 0.5,
    "a": 1,
    "an": 1,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
}
UNIT = r"h|hr|hrs|hour|hours|m|min|mins|minute|minutes"
UNIT_RE = re.compile(rf"^({UNIT})$", re.I)
SPAN_RE = re.compile(rf"^(\d+(?:\.\d+)?)({UNIT})?(?:(\d{{1,2}})(m|min|mins)?)?$", re.I)  # 2, 90m, 1h30, 1h30m
CLOCK_RE = re.compile(r"^(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?$", re.I)
HHMM_RE = re.compile(r"^(\d{2})(\d{2})$")
HHMM_AMPM_RE = re.compile(r"^(\d{1,2})(\d{2})(am|pm)$")
AMPM_RE = re.compile(r"^(am|pm|a\.m\.|p\.m\.)$", re.I)

TIMEY_WORDS = {
    *WEEKDAYS,
    *WEEKDAY_SHORT,
    *NUMBER_WORDS,
    *UNIT.split("|"),
    *"am pm noon midnight tonight tomorrow today window before after at in the current this evening morning".split(),
    *"afternoon night week next early late around by later reset resets ends until day days weeks usage my".split(),
    *"o'clock oclock".split(),
}
# the letters a time may hold beside its digits: 5pm, 45m, 1h30m, 3rd, 2d
TIME_UNITS = {
    *"am pm a p h hr hrs hour hours m min mins minute minutes".split(),
    *"st nd rd th d day days w wk wks week weeks s sec secs".split(),
}


def timey_word(word):
    """Can this word be part of a time? A time word, or digits with at most unit letters; never claude-opus-5-5."""
    word = word.strip(",.").lower()
    if word in TIMEY_WORDS:
        return True
    return bool(re.search(r"\d", word)) and all(letters in TIME_UNITS for letters in re.findall(r"[a-z]+", word))


def weekday_offset(word, now):
    """Days until the next such weekday, never today; None when the word names none."""
    word = word.lower().rstrip(",.")
    day = WEEKDAYS.index(word) if word in WEEKDAYS else WEEKDAY_SHORT.get(word)
    return None if day is None else (day - local(now).weekday()) % 7 or 7


def at_clock(now, days, hour, minute=0):
    """The epoch of hour:minute, <days> days after today; hour 24 is the next day's 0."""
    day = local(now) + timedelta(days=days + hour // 24)
    return day.replace(hour=hour % 24, minute=minute, second=0, microsecond=0).timestamp()


def clock_parts(text):
    """(hour, minute, "am" | "pm" | "") of a typed clock, or None."""
    for pattern in (CLOCK_RE, HHMM_RE, HHMM_AMPM_RE):
        found = pattern.match(text)
        if found:
            hour, minute, ampm = (*found.groups(), None)[:3]
            return int(hour), int(minute or 0), ampm or ""
    return None


def clock_hours(text, day, pm_hour):
    """([the hours of the day the typed clock can mean], minute), or None when it is no clock. pm_hour: the hour that
    `this afternoon` (15) or `tonight` (19) stands for, with which a bare clock is a pm one; 24 is the midnight ahead."""
    if text in ("noon", "midnight"):
        return [12 if text == "noon" else 0], 0
    parts = clock_parts(text)
    if not parts:
        return None
    hour, minute, ampm = parts
    if minute > 59 or hour > 23:
        return None
    if ampm:
        return ([hour % 12 + (12 if ampm == "pm" else 0)], minute) if 1 <= hour <= 12 else None
    if hour == 0 or hour > 12:
        return [hour], minute
    if hour == 12 and pm_hour >= 18:
        return [24], minute
    if hour == 12:
        return [0, 12] if day is None else [12], minute  # 12 tomorrow is noon
    if pm_hour:  # "tonight at 9"
        return [hour + 12], minute
    return [hour, hour + 12], minute


def clock_epoch(text, now, day=None, pm_hour=0):
    """The epoch of a typed clock: its next occurrence, or with <day> the one that many days after today."""
    parts = clock_hours(text.lower().replace("a.m.", "am").replace("p.m.", "pm"), day, pm_hour)
    if not parts:
        return None
    hours, minute = parts
    times = [at_clock(now, days, hour, minute) for hour in hours for days in ((0, 1) if day is None else (day,))]
    ahead = [ts for ts in times if ts > now]
    if day is None:
        return min(ahead, default=None)
    return min(ahead or times[-1:])  # today with the bare hour already past means the evening one


def read_clock(words, i, now, day=None, pm_hour=0):
    """A clock at words[i:], in one word or two ("9 pm"): (epoch, how many words), or (None, 0)."""
    for n in (2, 1):
        if i + n > len(words) or (n == 2 and not AMPM_RE.match(words[i + 1])):
            continue
        ts = clock_epoch(" ".join(words[i : i + n]), now, day, pm_hour)
        if ts is not None:
            return ts, n
    return None, 0


def unit_seconds(unit):
    return 3600 if unit.lower().startswith("h") else 60


def read_digits_span(words, i):
    """A span in digits at words[i:] ("90m", "1 hr 30 min"), at most four words: (seconds, how many), or (None, 0)."""
    seconds, j = 0.0, i
    while j < min(len(words), i + 4):
        found = SPAN_RE.match(words[j])
        if not found:
            break
        number, unit, minutes = found.group(1), found.group(2), found.group(3)
        if not unit:
            if j + 1 == len(words) or not UNIT_RE.match(words[j + 1]):
                break
            j += 1
            unit = words[j]
        seconds += float(number) * unit_seconds(unit) + int(minutes or 0) * 60
        j += 1
    return (seconds, j - i) if j > i else (None, 0)


def read_span(words, i):
    """A span at words[i:], its first number in digits or as a word ("two hours", "half an hour", "an hour 30 min")."""
    first = [word.lower() for word in words[i : i + 2]]
    unit = i + (2 if first in (["half", "a"], ["half", "an"]) else 1)
    if unit >= len(words) or first[0] not in NUMBER_WORDS or not UNIT_RE.match(words[unit]):
        return read_digits_span(words, i)
    seconds = NUMBER_WORDS[first[0]] * unit_seconds(words[unit])
    more, n = read_digits_span(words, unit + 1)
    return seconds + (more or 0), unit + 1 - i + n
