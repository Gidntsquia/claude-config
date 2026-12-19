"""Every figure: equal to the study file it cites, printed from numbers.json, and the same wherever it stands."""

import html
import json
import re

from figures import derive, is_study_file, load_file, precision, resolve_path
from report_text import KEY_RE

from checks.page import ASK_QUOTE, DATE_OR_TIME, NUM_RE, visible_text
from checks.results import bad, fails, ok

# what a wrong path, pattern or "derived" entry in numbers.json raises
BAD_ENTRY = (ArithmeticError, AttributeError, LookupError, TypeError, ValueError, re.error)

# parts of the page whose digits are not figures of the report
NOT_FIGURES = [
    re.compile(pattern, re.S)
    for pattern in (
        r'<(span|tspan) class="n[^"]*" data-key="[^"]+">.*?</\1>',
        r'<span class="src">\(.*?\)</span>',
        r'<span class="src"[^>]*>.*?</span>',
        r'<p[^>]*id="checked".*?</p>',
        r'<p class="question">.*?</p>',
        ASK_QUOTE.pattern,
        r'<span class="who">.*?</span>',
        r'<span class="id">.*?</span>',
        r"<title>.*?</title>",
        r'<text [^>]*class="axisnote">.*?</text>',
    )
]


class _Wrong(Exception):
    """What is wrong with one numbers.json entry."""


def check_numbers_match_sources(numbers, data, outdir):
    """every value is recomputed: a "derived" entry from the figures it names, any other from its study file and field"""
    for key, entry in numbers.items():
        try:
            _compare_with_source(numbers, entry, data, outdir)
        except _Wrong as problem:
            bad("numbers_match_sources", f"{key}: {problem}")
    if "numbers_match_sources" not in fails:
        ok("numbers_match_sources", f"{len(numbers)} figures match their sources")


def _compare_with_source(numbers, entry, data, outdir):
    value = entry.get("value")
    if "derived" in entry:
        derived = entry["derived"]
        found = _recomputed(numbers, derived)
        if not _close(found, value, precision(entry)):
            raise _Wrong(f"recomputed {found} from {derived.get('of')} ({derived['op']}) but numbers.json says {value}")
        return
    file, field = entry.get("file"), entry.get("field")
    if not file or not field:
        if value is None:
            return  # a 'not measured' entry may cite only the file that lacks it
        raise _Wrong("no file/field")
    found = _read_from_study(data, file, field, outdir)
    if value is None and found is not None:
        raise _Wrong(f"says not measured but {file} → {field} = {found}")
    if not _close(found, value, precision(entry)):
        raise _Wrong(f"{file} → {field} = {found}, numbers.json says {value}")


def _recomputed(numbers, derived):
    try:
        op = derived["op"]
        if op == "literal":
            return derived.get("value")
        if op == "mean_slice":
            start, end = derived.get("args", [0, None])
            part = numbers[derived["of"][0]]["value"][start:end]
            return sum(part) / len(part) if part else None
        return derive(op, [_single_value(numbers, key) for key in derived["of"]])
    except BAD_ENTRY as error:
        raise _Wrong(f"cannot recompute ({error})") from error


def _single_value(numbers, key):
    if key not in numbers:
        raise KeyError(f"derived from unknown key {key}")
    value = numbers[key].get("value")
    if isinstance(value, list):
        raise ValueError(f"{key} is a list; use mean_slice")
    return value


def _read_from_study(data, file, field, outdir):
    if not is_study_file(data, file, outdir):
        raise _Wrong(
            f"file {file} is a writer-made data file (inside the report dir or outside the data dir); "
            "figures come from study files only"
        )
    loaded = load_file(data, file)
    if loaded is None:
        raise _Wrong(f"file {file} not found under {data}")
    kind, content = loaded
    try:
        found = resolve_path(content, field) if kind == "json" else _matched(content, field, file)
    except BAD_ENTRY as error:
        raise _Wrong(f"{file} → {field}: {error}") from error
    return int(found) if isinstance(found, bool) else found


def _matched(text, pattern, file):
    m = re.search(pattern, text, re.M)
    if not m:
        raise KeyError(f"regex {pattern!r} not found in {file}")
    found = m.group(1) if m.groups() else m.group(0)
    return float(found.replace(",", "")) if re.fullmatch(r"[−+-]?\d[\d,]*(?:\.\d+)?", found) else found


def _close(a, b, decimals):
    """Equal, or equal once rounded to the precision the figure is printed with."""
    if a is None or b is None:
        return a is b
    if isinstance(a, list) or isinstance(b, list):
        both = isinstance(a, list) and isinstance(b, list)
        return both and len(a) == len(b) and all(_close(x, y, decimals) for x, y in zip(a, b))
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return a == b
    return abs(a - b) <= max(1e-9 * max(1, abs(a), abs(b)), 0.5 * 10**-decimals + 1e-12)


def _figure_spans(page):
    """(key, text) of every figure on the page"""
    spans = re.finditer(r'<(span|tspan) class="n[^"]*" data-key="([^"]+)">(.*?)</\1>', page, re.S)
    return [(html.unescape(m.group(2)), html.unescape(re.sub(r"<[^>]+>", "", m.group(3))).strip()) for m in spans]


def check_numbers_on_page(report):
    """every number a reader sees is a figure of numbers.json"""
    spans = _figure_spans(report.page)
    for key, _ in spans:
        if key not in report.numbers:
            bad("numbers_on_page", f"span cites unknown key {key}")
    rest = report.page
    for pattern in NOT_FIGURES:
        rest = pattern.sub(" ", rest)
    text = visible_text(rest)
    loose = []
    for m in NUM_RE.finditer(text):
        if not DATE_OR_TIME.match(m.group(0)):
            around = text[max(0, m.start() - 30) : m.end() + 20].replace("\n", " ").strip()
            loose.append(f"{m.group(0)!r} in “…{around}…”")
    if loose:
        bad("numbers_on_page", f"{len(loose)} numbers outside numbers.json spans: " + " | ".join(loose[:8]))
    else:
        ok("numbers_on_page", f"{len(spans)} number spans, 0 loose numbers")


def check_one_value(report):
    """a label has one value in numbers.json, and a key is printed one way on the page"""
    values = {}
    for entry in report.numbers.values():
        if entry.get("label"):
            values.setdefault(entry["label"].strip().lower(), set()).add(json.dumps(entry.get("value")))
    printed = {}
    for key, text in _figure_spans(report.page):
        number = re.match(r"[−+-]?[\d,]+(?:\.\d+)?", text)
        printed.setdefault(key, set()).add(number.group(0) if number else text)
    two_values = [label for label, found in values.items() if len(found) > 1]
    two_ways = {key: found for key, found in printed.items() if len(found) > 1}
    if two_values or two_ways:
        bad("one_value_per_quantity", f"labels with two values: {two_values[:5]}; keys printed two ways: {two_ways}")
    else:
        ok("one_value_per_quantity", f"{len(values)} labels, each one value")


def check_figures_resolve(report):
    """every {key} in report.md is in numbers.json, and so is every key a "derived" entry names; no digit is typed in prose"""
    if report.source is None:
        bad("figures", "no report.md")
        return
    numbers = report.numbers
    keys = KEY_RE.findall(report.source)
    missing = sorted({key for key in keys if key not in numbers})
    named = {key: entry["derived"].get("of", []) for key, entry in numbers.items() if "derived" in entry}
    unknown = {key: [k for k in of if k not in numbers] for key, of in named.items()}
    unknown = {key: of for key, of in unknown.items() if of}
    typed = _digits_typed(report.source)
    if missing or unknown or typed:
        bad("figures", f"unknown keys {missing[:6]}; derived of unknown {unknown}; digits typed in prose: {typed[:5]}")
    else:
        ok("figures", f"{len(set(keys))} keys in report.md all resolve; no digit typed in prose")


def _digits_typed(source):
    """Digits outside a {key}, an [[identifier]], code, the quote, the who line, a block, a heading and the sources line."""
    bare = re.sub(r"\{[A-Za-z0-9_]+@?\}|\[\[.*?\]\]|`[^`]*`|\[[^\]]*\]", " ", source)
    prose = [line for line in bare.splitlines() if not line.startswith(("> ", "~ ", "::", "📚", "#"))]
    return [
        f"{m.group(0)!r} in {line.strip()[:50]!r}"
        for line in prose
        for m in NUM_RE.finditer(line)
        if not DATE_OR_TIME.match(m.group(0))
    ]
