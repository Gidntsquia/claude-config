"""The words of a /run-agent line: how it is cut into tokens, the words run-agent knows, and the nearest known one.

Phone typing is loose: commas, `key=value`, `model+effort`, en and em dashes for `--`, and typos.
"""

import re

from time_words import AMPM_RE, CLOCK_RE, HHMM_AMPM_RE, HHMM_RE, WEEKDAYS

# These two and MODEL_ID_RE are every value a run passes on; any other is dropped and named on an `ignored:` line.
MODELS = ["fable", "opus", "sonnet", "haiku"]
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
MODEL_ID_RE = re.compile(r"^claude-[a-z0-9.-]+$")  # claude-opus-5-5, claude-sonnet-4-5-20250929

KNOWN = {
    *MODELS,
    *EFFORTS,
    *WEEKDAYS,
    *"window at in after until next reset resets when the ends before now".split(),
    *"tomorrow tonight today evening current usage this day days week weeks".split(),
    *"effort model dry run using with on resume continue yolo claude permissions skipped skip confirm no".split(),
    *"hours hour min minutes noon midnight am pm split pane new tab".split(),
}

# Phone keyboards mix straight and curly quotes, so any double quote closes any double quote and any single quote closes
# any single quote.
CLOSING_QUOTES = {'"': '"”“', "“": '"”“', "'": "'’‘", "‘": "'’‘"}


def spans(raw):
    """[(start, end, quoted)]: where the text of each token stands. Cut at white space; a quoted span is one token."""
    found, i = [], 0
    while i < len(raw):
        if raw[i].isspace():
            i += 1
            continue
        quotes = CLOSING_QUOTES.get(raw[i])
        start = i + 1 if quotes else i
        end = start
        while end < len(raw) and not (raw[end] in quotes if quotes else raw[end].isspace()):
            end += 1
        found.append((start, end, bool(quotes)))
        i = end + 1
    return found


def in_quotes(text):
    """The text as one quoted token: a double quote inside, straight or curly, would end it and becomes a single one."""
    return '"' + re.sub('["“”]', "'", text) + '"'


def split_dashed(part):
    """`--x`, `-x`, `–x`, `—x`, each with or without `=value`, as [flag] or [flag, value]; None for another word."""
    found = re.match(r"^(?:--|—|–|-(?!-))(\D.*)$", part)
    if not found:
        return None
    name, _, value = found.group(1).partition("=")
    flag = f"--{name}" if len(name) > 1 else f"-{name}"
    return [flag, value] if value else [flag]


def split_part(part):
    """One loose word as the plain words it stands for."""
    flag = split_dashed(part)
    if flag:
        return flag
    if re.match(r"^[A-Za-z][\w-]*[=:]", part):
        return [word for word in re.split(r"[=:]", part, maxsplit=1) if word]
    if part in ("=", ":"):
        return []
    if part.endswith("!") and len(part) > 1:  # "worker!": the bare "!" is no word of run-agent's, so it is asked about
        return [part[:-1], "!"]
    if part[0] in "=:":
        return [part[1:]]
    if "+" in part and part[0] not in "/~":
        return [word for word in part.split("+") if word]
    return [part]


def without_zone(tokens):
    """The tokens without the `ET` after a clock: `at 9:40 PM ET`, the way every printed time ends."""
    kept = []
    for word, quoted in tokens:
        before = kept[-1][0].lower() if kept and not kept[-1][1] else ""
        clock = before in ("noon", "midnight") or any(
            r.match(before) for r in (CLOCK_RE, HHMM_RE, HHMM_AMPM_RE, AMPM_RE)
        )
        if quoted or not clock or word.lower() not in ("et", "est", "edt"):
            kept.append((word, quoted))
    return kept


def tokenize(raw):
    """[(word, quoted)], the loose forms resolved; a quoted span stays as typed."""
    tokens = []
    for start, end, quoted in spans(raw):
        text = raw[start:end]
        if quoted:
            tokens.append((text, True))
        else:
            tokens += [(word, False) for part in text.split(",") if part for word in split_part(part)]
    return without_zone(tokens)


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, 1):
        row = [i]
        for j, char_b in enumerate(b, 1):
            row.append(min(previous[j] + 1, row[j - 1] + 1, previous[j - 1] + (char_a != char_b)))
        previous = row
    return previous[-1]


def nearest(word, pool):
    """The one word of pool that <word> is or is a typo of, else None. A typo is at most two edits away, one for a
    word of three letters or fewer; a word with a digit is never one."""
    word = word.lower()
    if word in pool:
        return word
    if not re.search(r"[a-z]", word) or re.search(r"\d", word):
        return None
    # `no` is known only so that it is not read as `now`; it is too short to be anyone's typo
    distances = {known: edit_distance(word, known) for known in pool if known != "no"}
    closest = min(distances.values(), default=99)
    found = [known for known, distance in distances.items() if distance == closest]
    return found[0] if len(found) == 1 and closest <= (1 if len(word) <= 3 else 2) else None


def accepted(kind, value):
    """The model or effort claude takes for <value> (a model id as it is, a typo corrected), or None."""
    if kind == "model" and MODEL_ID_RE.match(value.lower()):
        return value.lower()
    return nearest(value, MODELS if kind == "model" else EFFORTS)
