"""How the report opens: the form picked for it in NOTES.md ## Openings, and the subject of its first sentence."""

import re

from report_text import FORMS, ID_RE, KEY_RE, ledger_path, report_sections

from checks.outline import quantities
from checks.page import one_line, sentences
from checks.results import bad, ok
from checks.style import STOP

ANY_FORM = "|".join(FORMS)
RUNNER_UP = re.compile(rf"^\W*runner[- ]?up\W*\s*[:=]?\s*\**`?({ANY_FORM})\b", re.I)
FIT = re.compile(rf"^\W*fit\W*\s*[:=]\s*`?({ANY_FORM})`?\s*[—:-]+\s*(no[- ]fit|fit)\b\s*[—:-]*\s*(.*)$", re.I)


def check_opening_ledger(report):
    """NOTES.md ## Openings scores all five forms, names two runners-up and picks a form that fits; the form repeats the last
    report's only when the pick line says why it beat the runner-up; the title's shape differs from the last two reports'"""
    rows, unreadable = report.ledger
    lines = ", ".join(map(str, unreadable))
    left_out = f"; {ledger_path()}: line {lines} is not JSON, left out" if unreadable else ""
    own = next((i for i, row in enumerate(rows) if report.owns(row)), None)
    if own is None:
        ok("opening_ledger", "not in the ledger (no full build.py build of this folder), skipped" + left_out)
        return
    form, shape = rows[own].get("form"), rows[own].get("title_shape")
    last_two = [row for row in rows[:own] if not report.owns(row)][-2:]
    notes = [line.strip() for line in (report.notes_section("Openings") or "").splitlines()]
    fits = {m.group(1).lower(): (m.group(2).lower().replace(" ", "-"), m.group(3)) for m in map(FIT.match, notes) if m}
    problems = []
    if form not in FORMS:
        problems.append(
            f"ledger form {form!r}: NOTES.md ## Openings needs a 'pick: <form>' line, one of {', '.join(FORMS)}"
        )
    problems += _scoring_problems(form, notes, fits)
    if form and last_two and last_two[-1].get("form") == form:
        fault = _repeat_fault(notes)
        if fault:
            problems.append(
                f"form {form!r} repeats the last ledger entry ({last_two[-1].get('out')}) and the pick line {fault}"
            )
    problems += [
        f"title shape {shape!r} repeats {row.get('out')}"
        for row in last_two
        if shape and row.get("title_shape") == shape
    ]
    if problems:
        bad("opening_ledger", "; ".join(problems) + left_out)
        return
    fitting = ", ".join(name for name in FORMS if fits[name][0] == "fit")
    before = ", ".join(f"{row.get('form')} / {row.get('title_shape')!r}" for row in last_two) or "none"
    ok("opening_ledger", f"form {form} (fit: {fitting}), title shape {shape!r}; last two: {before}{left_out}")


def _scoring_problems(form, notes, fits):
    runners_up = [line for line in notes if RUNNER_UP.match(line)]
    reasoned = [line for line in runners_up if len(re.split(r"[—:-]\s", line, maxsplit=2)[-1].split()) >= 3]
    if len(reasoned) < 2:
        yield (
            f"NOTES.md ## Openings names {len(reasoned)} runners-up with a reason "
            "(needs two 'runner-up: <form> — why' lines)"
        )
    missing = [name for name in FORMS if name not in fits]
    if missing:
        yield (
            f"## Openings scores {len(fits)} of five forms "
            f"(no 'fit: <form> — fit|no-fit — detail' line for {', '.join(missing)})"
        )
    score, detail = fits.get(form, (None, ""))
    if score == "no-fit":
        yield f"the pick {form!r} is scored no-fit in ## Openings"
    if score == "fit" and len(detail.split()) < 3:
        yield f"the fit line for {form!r} names no detail from the data"


def _repeat_fault(notes):
    """What the "pick:" line lacks to take the last report's form again, None when it says why that beat the runner-up."""
    pick = next((line for line in notes if re.match(r"^\W*pick\W*\s*[:=]", line, re.I)), None)
    if pick is None:
        return "is missing"
    reason = re.split(r"[—:]\s", pick, maxsplit=2)[-1]
    if re.search(r"\b(as well|tie|tied|equally|just as)\b", reason, re.I):
        return "calls the runner-up as good a fit (a tie goes to the form not used last)"
    runners_up = [m.group(1) for m in map(RUNNER_UP.match, notes) if m]
    names_one = re.search(r"runner[- ]?up|" + "|".join(runners_up or ["runner-up"]), reason, re.I)
    return None if names_one and len(reason.split()) >= 6 else "does not say why it beat the runner-up"


def check_opening_subject(report):
    """the scene (the first sentence after the who line and label) names the ask's noun, and no session, run or machine that
    none of its figures belongs to"""
    if report.source is None:
        bad("opening_subject", "no report.md")
        return
    scene = _scene_sentence(report.source)
    if not scene:
        bad("opening_subject", "no scene sentence after the who line")
        return
    problems = [
        f"[[{name}]] names a session, run or machine that no {{key}} in the sentence belongs to"
        for name in _foreign_identifiers(scene, report)
    ]
    problems += [f"names the machine {host!r}" for host in re.findall(r"\b[A-Z][\w]*-PC\b", scene)]
    nouns = _ask_nouns(report)
    named = next((" ".join(noun) for noun in nouns if _has_phrase(scene, noun)), None)
    # a report built before NOTES.md listed quantities was written without the noun rule
    noun_rule = report.built or quantities(report)
    if noun_rule and not named:
        problems.append(f"names none of the ask's nouns {[' '.join(noun) for noun in nouns]}")
    if problems:
        bad("opening_subject", f'scene "{scene[:110]}": ' + "; ".join(problems[:4]))
        return
    exempt = "" if noun_rule or named else " (noun rule not applied: report predates it)"
    ok("opening_subject", f"scene names {named!r}{exempt}, no foreign session/run/machine identifier")


def _scene_sentence(source):
    """The first sentence after the who line, past a one-line label ("[[Number 4]] was next round's battles.")."""
    _, opening = report_sections(source)[0]
    _, who, below = opening.partition("\n~ ")
    text = below.partition("\n")[2] if who else opening
    paragraphs = [one_line(p) for p in re.split(r"\n\s*\n", text)]
    paragraphs = [p for p in paragraphs if p and not p.startswith(("::", ">"))]
    if len(paragraphs) > 1 and _is_label(paragraphs[0]):
        paragraphs = paragraphs[1:]
    return sentences(paragraphs[0])[0] if paragraphs else ""


def _is_label(paragraph):
    return len(sentences(paragraph)) == 1 and len(paragraph.split()) <= 9 and "{" not in paragraph


def _foreign_identifiers(scene, report):
    runs = {str(entry["run"]).strip() for entry in report.numbers.values() if entry.get("run")}
    own = {str(report.entry(key).get("run") or "").strip() for key in KEY_RE.findall(scene)}
    names = [name for name in ID_RE.findall(scene) if name.strip() not in own]
    return [name for name in names if name.strip() in runs or _looks_like_session(name.strip())]


def _looks_like_session(name):
    """True for a hash with digits and letters, and for a name that says session, run or machine."""
    is_hash = re.fullmatch(r"[0-9a-f]{6,}(?:-[0-9a-f]+)*", name, re.I)
    if is_hash and re.search(r"\d", name) and re.search(r"[a-f]", name, re.I):
        return True
    return re.search(r"\b(session|run|machine|host|pc)\b|-pc\b|\.jsonl\b", name, re.I) is not None


def _ask_nouns(report):
    """The last two words of each run of content words in the first outline row's clause, and the title's subject word."""
    rows = report.outline["rows"] if report.outline else []
    title = report_sections(report.source)[0][0]
    nouns = [run[-2:] for run in _content_runs(rows[0]["clause"] if rows else "")]
    return nouns + [run[-1:] for run in _content_runs(title)[:1]]


def _content_runs(text):
    """'the global base context of my Claude code' → [['global', 'base', 'context'], ['claude', 'code']]"""
    runs = [[]]
    for word in re.findall(r"[a-z0-9][\w'’-]*", text.lower()):
        if word in STOP:
            runs.append([])
        else:
            runs[-1].append(word)
    return [run for run in runs if run]


def _has_phrase(sentence, words):
    plural = [re.escape(word) + ("s?" if word[-1].isalpha() else "") for word in words]
    return re.search(r"(?<!\w)" + r"\s+".join(plural) + r"(?!\w)", sentence, re.I) is not None
