"""What the user changed in the plan (--fix): drop <id>, keep <id>, <id> -> S[:W[.P]]."""

import re

ID = r"([0-9a-f-]{4,})"
DROP = re.compile(rf"(?:drop|remove|skip)\s+{ID}", re.I)
KEEP = re.compile(rf"(?:keep|restore|add)\s+{ID}", re.I)
MOVE = re.compile(rf"{ID}\s*(?:->|=>|→|to)\s*([^\s:.]+)(?::(\d+)(?:\.(\d+))?)?", re.I)


class CorrectionError(Exception):
    """A correction that cannot be applied, and why."""


def number(digits):
    return None if digits is None else int(digits)


def find(choice, prefix):
    """The one session an id prefix names. One the rules set aside comes back by being named."""
    chosen = [candidate for candidate in choice.chosen if candidate.id.startswith(prefix)]
    aside = [entry for entry in choice.set_aside if entry[0].id.startswith(prefix)]
    if not chosen and len(aside) == 1:
        choice.set_aside.remove(aside[0])
        choice.chosen.append(aside[0][0])
        return aside[0][0]
    matches = chosen or aside
    if not matches:
        raise CorrectionError(f"{prefix}: no such session in the plan")
    if len(matches) > 1:
        raise CorrectionError(f"{prefix}: matches {len(matches)} sessions")
    return matches[0]


def correct(choice, text, places):
    """Applies one correction to the choice, or to `places`: session id -> (tmux session, window, pane)."""
    drop, keep, move = (pattern.fullmatch(text) for pattern in (DROP, KEEP, MOVE))
    if drop:
        candidate = find(choice, drop.group(1).lower())
        choice.chosen.remove(candidate)
        choice.refused.append((candidate, "dropped by user"))
        places.pop(candidate.id, None)
    elif keep:
        find(choice, keep.group(1).lower())
    elif move:
        candidate = find(choice, move.group(1).lower())
        places[candidate.id] = (move.group(2), number(move.group(3)), number(move.group(4)))
    else:
        usage = "use 'drop <id>', 'keep <id>' or '<id> -> S:W[.P]'"
        raise CorrectionError(f"cannot read correction: {text!r} ({usage})")


def apply_corrections(choice, corrections):
    """Returns the places the user asked for and what could not be applied."""
    places, errors = {}, []
    for text in corrections:
        try:
            correct(choice, text.strip(), places)
        except CorrectionError as error:
            errors.append(str(error))
    return places, errors
