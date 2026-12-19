"""Four slips a reader strikes: a unit said twice, a hairline nobody mentions, the study's method as a sentence's subject."""

import re

from figures import is_number
from report_text import KEY_RE, report_sections

from checks.outline import body_sentences, middle_sections, names_item
from checks.page import SENTENCE_END, one_line
from checks.results import bad, settle

SLIVER = 0.03  # share of a split bar under which a segment is a hairline
SMALL = re.compile(r"\b(small|little|sliver)\b", re.I)
WORD = re.compile(r"[A-Za-z][\w-]*")
MACHINERY = re.compile(
    r"\b(the (?:audit|script|study))\b(?:\s+(?!and\b|or\b)[\w’'-]+){0,2}?\s+"
    r"(counts?|counted|counting|borrow(?:s|ed)?|ran|runs?|measur(?:es|ed|e)|tall(?:ies|ied|y)|reads?|took|takes?|"
    r"used|uses?|prefers?|preferred|picks?|picked|chose|chooses?)\b",
    re.I,
)


def check_doubled_unit(report):
    """a figure prints its unit, so the unit's word does not follow it; an abbreviation is not followed by what it stands for"""
    if report.source is None:
        bad("doubled_unit", "no report.md")
        return
    problems = []
    for paragraph in re.split(r"\n\s*\n", report.source):
        if not paragraph.lstrip().startswith(("::", "#", ">", "~ ")):
            text = one_line(paragraph)
            problems += [*_units_repeated(text, report), *_abbreviations_expanded(KEY_RE.sub("N", text))]
    settle(
        "doubled_unit",
        list(dict.fromkeys(problems[:5])),
        "no {key} followed by its own unit word, no abbreviation followed by its expansion",
    )


def _units_repeated(text, report):
    for m in KEY_RE.finditer(text):
        key = m.group(1)
        unit = str(report.entry(key).get("unit") or "").strip()
        rest = text[m.end() :]
        following = re.match(r"\s+([A-Za-z][\w-]*)", rest)
        if not unit:
            continue
        if following and _singular(following.group(1)) == _singular(unit):
            yield f"{{{key}}} (unit {unit!r}) is followed by {following.group(1)!r}: {_sentence_at(text, m.start())!r}"
        elif re.fullmatch(r"[A-Z]{2,6}", unit) and _spells_out(rest, unit):
            yield f"{{{key}}} prints {unit!r} and the prose spells it out after: {_sentence_at(text, m.start())!r}"


def _singular(word):
    word = word.lower()
    return word[:-1] if word.endswith("s") else word


def _spells_out(text, unit):
    """True for "Fable-equivalent tokens …" and "… (FE)" right after a figure whose unit is FE."""
    in_brackets = re.match(rf"\s+((?:[A-Za-z][\w-]*\s+){{0,4}})\({unit}\)", text)
    return bool(in_brackets) or _starts_with_expansion(WORD.findall(text[:80])[:4], unit)


def _starts_with_expansion(words, abbreviation):
    """True when the initials of the first words, hyphenated parts counted, are the abbreviation."""
    initials = ["".join(part[0] for part in word.split("-") if part).upper() for word in words]
    return any("".join(initials[:count]) == abbreviation for count in range(1, len(words) + 1))


def _abbreviations_expanded(text):
    for m in re.finditer(r"\b([A-Z]{2,6})\s+((?:[A-Za-z][\w-]*\s*){1,4})", text):
        abbreviation, words = m.group(1), WORD.findall(m.group(2))
        if _starts_with_expansion(words, abbreviation) and not words[0].isupper():
            sentence = _sentence_at(text, m.start())
            yield f"{abbreviation!r} is followed by its expansion {' '.join(words)!r}: {sentence!r}"


def _sentence_at(text, position):
    """The start of the sentence that holds this character."""
    start = 0
    for end in SENTENCE_END.finditer(text):
        if end.start() >= position:
            return text[start : end.start()].strip()[:90]
        start = end.end()
    return text[start:].strip()[:90]


def check_split_sliver(report):
    """a ::split segment under 3% of its total is a hairline: a sentence of its section gives its figure, or names it as
    small, little or a sliver"""
    if report.source is None:
        bad("split_sliver", "no report.md")
        return
    problems, count = [], 0
    for heading, body in report_sections(report.source):
        for spec in re.findall(r"^::split\s+(.*)$", body, re.M):
            total_key, segments = _split_segments(spec, report)
            count += len(segments)
            total = report.value(total_key.strip("{}"))
            for key, label in segments:
                value = report.value(key)
                if not (is_number(total) and is_number(value) and total) or value / total >= SLIVER:
                    continue
                if not any(_mentions(sentence, key, label) for sentence in body_sentences(body)):
                    problems.append(
                        f"{heading[:40]!r}: segment {label!r} ({{{key}}}) is {100 * value / total:.1f}% of {total_key} and no "
                        "sentence names it with small/little/sliver or its figure"
                    )
    passed = f"{count} split segments, every one under 3% named in its section" if count else "no ::split block"
    settle("split_sliver", problems, passed, shown=5)


def _split_segments(spec, report):
    """ "total | key key | labels=a b" → (the total's key as written, [(key, label)])"""
    total, *options = [part.strip() for part in spec.split("|")]
    keys = re.sub(r"[{}]", "", options[0]).split() if options else []
    labels = next((option[len("labels=") :].split() for option in options if option.startswith("labels=")), [])
    named = [label.replace("_", " ") for label in labels[: len(keys)]]
    named += [report.entry(key).get("label", key) for key in keys[len(named) :]]
    return total, list(zip(keys, named))


def _mentions(sentence, key, label):
    return names_item(sentence, f"{{{key}}}") or (names_item(sentence, label) and SMALL.search(sentence))


def check_machinery_aside(report):
    """a middle sentence about how the study counted ("the audit counts …") stands only where it carries the section's
    settling figure"""
    if report.source is None:
        bad("machinery_aside", "no report.md")
        return
    problems, count = [], 0
    for heading, body in middle_sections(report.source):
        settling = set((report.outline_row(heading) or {}).get("keys", []))
        for sentence in body_sentences(body):
            if not MACHINERY.search(sentence):
                continue
            count += 1
            figures = set(KEY_RE.findall(sentence))
            if not (figures & settling if settling else figures):
                wanted = sorted(settling) or "no outline row"
                problems.append(f'{heading[:30]!r}: "{sentence[:110]}" (settles with {wanted})')
    passed = "no middle sentence about how the study counted"
    if count:
        passed = f"{count} method sentences in the middle, each carrying its section's settling figure"
    settle("machinery_aside", problems, passed, shown=4)
