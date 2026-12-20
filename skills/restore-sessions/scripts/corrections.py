"""What the user changed in the plan (--fix): drop <id>, keep <id>, <id> -> S[:W[.P]]. For drop and keep a few words
that name a session do too: "keep web shop worker"."""

import os
import re

from session_names import best_named

ID = r"([0-9a-f-]{4,})"
DROP = re.compile(r"(?:drop|remove|skip|except)\s+(.+)", re.I)
KEEP = re.compile(r"(?:keep|restore|add|also)\s+(.+)", re.I)
MOVE = re.compile(rf"{ID}\s*(?:->|=>|→|to)\s*([^\s:.]+)(?::(\d+)(?:\.(\d+))?)?", re.I)


class CorrectionError(Exception):
    """A correction that cannot be applied, and why."""


def number(digits):
    return None if digits is None else int(digits)


class Corrections:
    """Changes the choice; `places` gets what `->` asks for: session id -> (tmux session, window, pane)."""

    def __init__(self, choice, library, running):
        self.choice, self.library, self.running = choice, library, running
        self.places = {}

    def apply(self, text):
        drop, keep, move = (pattern.fullmatch(text) for pattern in (DROP, KEEP, MOVE))
        if drop:
            self._drop(drop.group(1))
        elif keep:
            self._keep(keep.group(1))
        elif move:
            candidate = self._bring_back(move.group(1).lower())
            self.places[candidate.id] = (move.group(2), number(move.group(3)), number(move.group(4)))
        else:
            usage = "use 'drop <id>', 'keep <id>' or '<id> -> S:W[.P]'"
            raise CorrectionError(f"cannot read correction: {text!r} ({usage})")

    def _drop(self, what):
        if re.fullmatch(ID, what, re.I):
            candidate = self._only(self._starting_with(what.lower(), self.choice.chosen), what)
            if not candidate:
                raise CorrectionError(f"{what}: no such session in the plan")
        else:
            candidate = best_named(self.choice.chosen[::-1], what)
        if candidate:  # words that name nothing in the plan: it stays out already
            self.choice.chosen.remove(candidate)
            self.choice.set_aside.append((candidate, "dropped by user"))
            self.places.pop(candidate.id, None)

    def _keep(self, what):
        if re.fullmatch(ID, what, re.I):
            self._bring_back(what.lower())
            return
        open_now = {candidate.id for candidate, _ in self.choice.running if candidate.id in self.running}
        candidate = self._known_by_name(what) or self.library.by_name(what, self.running)
        if candidate:
            self._add(candidate)
        elif best_named([one for one, _ in self.choice.running if one.id in open_now], what):
            raise CorrectionError(f"already open: {what}")
        else:
            raise CorrectionError(f"not found: {what}")

    def _known_by_name(self, what):
        """A session named by its words in the plan already."""
        return best_named(self.choice.chosen[::-1], what)

    def _bring_back(self, prefix):
        """The one session an id prefix names, in the plan or not."""
        known = [*self.choice.chosen, *self.choice.recent, *(one for one, _ in self.choice.set_aside)]
        candidate = self._only(self._starting_with(prefix, known) or self.library.by_id(prefix), prefix)
        if not candidate:
            raise CorrectionError(f"{prefix}: no such session")
        if candidate.id in self.running:
            raise CorrectionError(f"{prefix}: already open")
        if not os.path.isdir(candidate.cwd or "/nonexistent"):
            raise CorrectionError(f"{prefix}: its folder is gone: {candidate.cwd or '(none)'}")
        self._add(candidate)
        return candidate

    def _add(self, candidate):
        choice = self.choice
        choice.recent = [one for one in choice.recent if one.id != candidate.id]
        for pairs in (choice.set_aside, choice.running):
            pairs[:] = [pair for pair in pairs if pair[0].id != candidate.id]
        if candidate.id not in {one.id for one in choice.chosen}:
            choice.chosen.append(candidate)

    @staticmethod
    def _starting_with(prefix, candidates):
        return [candidate for candidate in candidates if candidate.id.startswith(prefix)]

    @staticmethod
    def _only(matches, prefix):
        if len(matches) > 1:
            raise CorrectionError(f"{prefix}: matches {len(matches)} sessions")
        return matches[0] if matches else None


def apply_corrections(choice, texts, library, running):
    """Returns the places the user asked for and what could not be applied."""
    corrections, errors = Corrections(choice, library, running), []
    for text in texts:
        try:
            corrections.apply(text.strip())
        except CorrectionError as error:
            errors.append(str(error))
    return corrections.places, errors
