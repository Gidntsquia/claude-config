"""A report folder as the checks read it: every file once."""

import functools
import json
import os
import re

from report_text import ledger_path, markdown_section, read_text

from checks.outline import parse_outline
from checks.page import one_line


def _read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class Report:
    """numbers.json and report.html must be there; every other file may be missing (None), and its check says so."""

    def __init__(self, outdir, data=None, traps=None, expected=None, mode=None):
        self.outdir = outdir
        self.data = data or os.path.dirname(os.path.abspath(outdir))
        self.numbers = _read_json(self.path("numbers.json"))
        with open(self.path("report.html"), encoding="utf-8") as f:
            self.page = f.read()
        self.source = read_text(self.path("report.md"))
        self.notes = read_text(self.path("NOTES.md"))
        self.traps = read_text(traps) if traps else None
        self.expected = _read_json(expected) if expected else None
        self.mode = mode or self._mode_of_page()
        measured = read_text(self.path("cards", "measure.json"))
        self.measure = json.loads(measured) if measured is not None else None
        outline = read_text(self.path("outline.md"))
        self.outline = parse_outline(outline) if outline is not None else None
        self._read_findings()

    def path(self, *names):
        return os.path.join(self.outdir, *names)

    def _read_findings(self):
        """checker/findings.json as a list of findings, None when there is no such file or it holds no list."""
        text = read_text(self.path("checker", "findings.json"))
        self.findings, self.findings_fault = None, None
        if text is None:
            return
        try:
            entries = json.loads(text)
        except ValueError:
            self.findings_fault = "is not JSON"
            return
        if isinstance(entries, list):
            self.findings = [entry for entry in entries if isinstance(entry, dict)]
        else:
            self.findings_fault = "is not a list of findings"

    def _mode_of_page(self):
        m = re.search(r'<body data-mode="(\w+)"', self.page)
        return m.group(1) if m else "desktop"

    @functools.cached_property
    def question(self):
        """The study's question.txt, beside its data or one folder up; "" when it has none."""
        data = os.path.abspath(self.data)
        texts = (read_text(os.path.join(folder, "question.txt")) for folder in (data, os.path.dirname(data)))
        return next((text for text in texts if text is not None), "")

    def notes_section(self, name):
        return None if self.notes is None else markdown_section(self.notes, name)

    def value(self, key):
        return self.entry(key).get("value")

    def entry(self, key):
        return self.numbers.get(key) or {}

    def outline_row(self, heading):
        """The outline's row for this heading, None when it has none."""
        rows = self.outline["rows"] if self.outline else []
        return next((row for row in reversed(rows) if one_line(row["heading"]) == one_line(heading)), None)

    @functools.cached_property
    def ledger(self):
        """(the ledger's entries, the numbers of the lines that are not JSON)"""
        entries, unreadable = [], []
        for number, line in enumerate((read_text(ledger_path()) or "").splitlines(), 1):
            if line.strip():
                try:
                    entries.append(json.loads(line))
                except ValueError:
                    unreadable.append(number)
        return entries, unreadable

    def owns(self, entry):
        return entry.get("out") == os.path.realpath(self.outdir)

    @property
    def built(self):
        """True when build.py made this report: it has an entry in the ledger."""
        return any(map(self.owns, self.ledger[0]))
