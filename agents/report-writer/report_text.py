"""What report.md, NOTES.md and the ledger look like: read by build.py and by the checks in agents/evals/report-writer/."""

import os
import re
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
KEY_RE = re.compile(r"\{([A-Za-z0-9_]+)@?\}")  # a figure: {key}, or {key@} with its run's name
ID_RE = re.compile(r"\[\[(.+?)\]\]")  # an identifier: [[gen 7]]
FORMS = ("moment", "log-line", "break", "expected-vs-got", "person")  # the five ways a report may open
BLOCK_KINDS = ("bars", "table", "split", "pair")
NOT_PROSE = (
    "::",
    ">",
    "~ ",
    "#",
    "📚",
    "---",
)  # a block, the quote, the who line, a heading, the sources, a card break


def utf8_streams():
    """Windows: Python's stdout is cp1252 and turns each newline into CRLF. Print UTF-8 with plain newlines everywhere."""
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", newline="\n")


def read_text(path):
    """The file's text, or None when there is no such file."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def prose_lines(text):
    """The non-empty lines that are the writer's prose."""
    return [line for line in text.splitlines() if line.strip() and not line.strip().startswith(NOT_PROSE)]


def prose_words(body):
    """The number of prose words in a section: a {key} is one word, an [[id]] its words."""
    count = 0
    for line in prose_lines(body):
        line = ID_RE.sub(r"\1", KEY_RE.sub("N", line.strip()))
        count += sum(1 for word in line.split() if re.search(r"\w", word))
    return count


def report_sections(source):
    """report.md as [(heading, body)]: the # title with everything up to the first ## (the opening card), then every ##"""
    opening, *rest = re.split(r"^## ", source, flags=re.M)
    title = re.search(r"^# (.+)$", opening, re.M)
    sections = [(title.group(1).strip(), opening[title.end() :]) if title else ("", opening)]
    for section in rest:
        heading, *lines = section.splitlines()
        sections.append((heading.strip(), "\n".join(lines)))
    return sections


def notes_section(outdir, name):
    """The text under "## <name>" in the report folder's NOTES.md, None when the file or the section is not there."""
    notes = read_text(os.path.join(outdir, "NOTES.md"))
    return None if notes is None else markdown_section(notes, name)


def markdown_section(text, name):
    m = re.search(rf"^##\s*{name}\s*$(.*?)(?=^##\s|\Z)", text, re.S | re.M)
    return m.group(1) if m else None


def table_cells(line):
    """The cells of one row of a Markdown table."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def ledger_path():
    """ledger.jsonl holds one line per built report: its opening form and its title's shape."""
    evals = os.path.join(os.path.dirname(HERE), "evals", "report-writer")
    return os.environ.get("REPORT_LEDGER") or os.path.join(evals, "ledger.jsonl")
