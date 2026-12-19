"""What the report calls builders, checkers and criteria: names and titles in place of ids."""

import os
import re

from .directions import direction
from .runs import builders, phase_of, wt_root
from .wording import cap, flat

ORDINALS = ("first", "second", "third", "fourth", "fifth")


class Names:
    """names for one run's report"""

    def __init__(self, run, st, items):
        self._run, self._st = run, st
        self._by_phase = {}
        self._last_phase = phase_of(st, st.get("round", 1))
        self._worktrees = wt_root(st)
        self._titles = {item["id"]: flat(item["short"]) for item in items}

    def builder(self, phase, k):
        """ "the <Name> builder" after the `Name:` line of builder k's direction; "the first builder" in a phase whose
        names are missing or not all different"""
        if phase not in self._by_phase:
            names = [direction(self._run, phase, j).get("name", "") for j in builders(self._st)]
            different = all(names) and len({name.lower() for name in names}) == len(names)
            usable = different and not any(re.search(r"\b[bkc][0-9]+\b", name) for name in names)
            self._by_phase[phase] = names if usable else ORDINALS
        return f"the {self._by_phase[phase][k - 1]} builder"

    def key(self, phase):
        """which builder is which, for the comment under a screen"""
        return "names: " + ", ".join(f"{self.builder(phase, k)} is b{k}" for k in builders(self._st))

    def scrub(self, text, phase=0):
        """text without builder, checker and criterion ids and worktree paths: a criterion id becomes its short title,
        a builder id the builder's name in the phase (the last one when none is given), and anything else shaped like
        an id is spelled out"""
        text = flat(text).replace("…", "...")
        for folder in (self._worktrees, os.path.dirname(self._worktrees)):
            text = re.sub(re.escape(folder) + r"/?\S*", "the build folder", text)
        text = re.sub(r"\S*/wt/\S*", "the build folder", text)
        for cid in sorted(self._titles, key=len, reverse=True):
            text = re.sub(rf"(?<![\w/.-]){re.escape(cid)}(?![\w/-])", lambda _, c=cid: f'"{self._titles[c]}"', text)
        for letter, what in (("b", "version"), ("k", "checker")):
            text = self._name_owner(text, letter, what, phase or self._last_phase)
        words = {"b": "builder", "k": "checker", "c": "check"}
        return re.sub(r"\b([bkc])([0-9]+)\b", lambda found: f"{words[found[1]]} {found[2]}", text)

    def _name_owner(self, text, letter, what, phase):
        numbers = "".join(map(str, builders(self._st)))

        def named(found):
            words = f"{self.builder(phase, int(found[1]))}'s {what}"
            opens_sentence = re.search(r'(^|[.!?]["\']?\s)$', text[: found.start()])
            return cap(words) if opens_sentence else words

        return re.sub(rf"(?<![\w/.-]){letter}([{numbers}])(?![\w/-])", named, text)
