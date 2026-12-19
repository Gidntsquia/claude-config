"""A figure's value: read from the study file and field its numbers.json entry cites, or derived from other figures."""

import functools
import json
import os
import re
import statistics

PATH_TOKEN = re.compile(r"\[[^\]]+\]|[^.\[\]]+")
FILTER = re.compile(r"([^!=~<>]+)(!=|!~|=|~|>|<)(.*)$")


def _stdev(numbers):
    if len(numbers) < 2:
        return 0.0
    mean = sum(numbers) / len(numbers)
    return (sum((x - mean) ** 2 for x in numbers) / (len(numbers) - 1)) ** 0.5


# mean and stdev are written out: statistics.mean and statistics.stdev round the last digit of some values differently,
# and that digit stands in the numbers.json of reports already built
AGGREGATES = {
    "sum": sum,
    "mean": lambda xs: sum(xs) / len(xs),
    "min": min,
    "max": max,
    "median": statistics.median,
    "stdev": _stdev,
    "ci95": lambda xs: 1.96 * _stdev(xs) / len(xs) ** 0.5,
}

DERIVATIONS = {
    "mean": lambda v: sum(v) / len(v),
    "sum": sum,
    "diff": lambda v: v[0] - v[1],
    "ratio": lambda v: v[0] / v[1],
    "pct": lambda v: v[0] / v[1] * 100,
    "pct_change": lambda v: (v[0] - v[1]) / v[1] * 100,
    "spread": lambda v: max(v) - min(v),
    "mul": lambda v: v[0] * v[1],
    "min": min,
    "max": max,
    "count": len,
}


def resolve_path(obj, field):
    """The value at `field`: a.b[0].c, [name=foo].x (exactly one match), [?name=foo] (every match, a filter),
    [?case~c9] (contains), gens[-1].wall, buckets.* (list of values). A trailing |agg (mean, sum, count, min, max, median,
    stdev, ci95, first, last) reduces a list to one number, so a figure can be a mean over filtered rows of a jsonl file."""
    path, agg = field, ""
    if "|" in field:
        path, agg = field.rsplit("|", 1)
    current = obj
    for token in PATH_TOKEN.findall(path.strip()):
        if current is None:
            return None
        current = _step(current, token)
    agg = agg.strip()
    if not agg:
        return current
    if not isinstance(current, list):
        raise KeyError(f"|{agg} on a non-list")
    return aggregate(agg, current)


def _step(current, token):
    """One token of a path applied to the value reached so far."""
    if token.startswith("["):
        return _select(current, token)
    if token == "*":
        return list(current.values()) if isinstance(current, dict) else list(current)
    if isinstance(current, list):
        return [item[token] for item in current]
    return current[token]


def _select(current, token):
    """A bracket token: [?filter], [key=value] or [index]."""
    inner = token[1:-1]
    if inner.startswith("?"):
        if not isinstance(current, list):
            raise KeyError(f"filter {token} on non-list")
        return [row for row in current if _passes(row, inner[1:])]
    if "=" not in inner:
        return current[int(inner)]
    key, value = inner.split("=", 1)
    if not isinstance(current, list):
        raise KeyError(f"selector {token} on non-list")
    found = [row for row in current if str(row.get(key)) == value]
    if len(found) != 1:
        raise KeyError(f"selector {token} matched {len(found)}")
    return found[0]


def _passes(row, condition):
    """k=v (string equality), k!=v, k~v (v in str(k)), k!~v, k>v / k<v (numeric)"""
    m = FILTER.match(condition)
    if not m or not isinstance(row, dict):
        raise KeyError(f"bad filter {condition!r}")
    key, op, wanted = m.group(1).strip(), m.group(2), m.group(3)
    value = row.get(key)
    text = "" if value is None else str(value)
    if op in ("=", "!="):
        return (text == wanted) == (op == "=")
    if op in ("~", "!~"):
        return (wanted in text) == (op == "~")
    try:
        return float(value) > float(wanted) if op == ">" else float(value) < float(wanted)
    except (TypeError, ValueError):
        return False


def aggregate(agg, items):
    """`items` reduced to one value by the named aggregate; None for an empty list, except for count."""
    if agg == "count":
        return len(items)
    if agg in ("first", "last"):
        return items[0 if agg == "first" else -1] if items else None
    numbers = [_as_number(item, agg) for item in items]
    if not numbers:
        return None
    if agg not in AGGREGATES:
        raise KeyError(f"unknown aggregate |{agg}")
    return AGGREGATES[agg](numbers)


def _as_number(item, agg):
    if isinstance(item, bool):
        return int(item)
    if isinstance(item, (int, float)):
        return item
    if item is None:
        raise KeyError(f"|{agg} over a null")
    if not isinstance(item, str):
        raise KeyError(f"|{agg} over {type(item).__name__}")
    try:
        return float(item.replace(",", ""))
    except ValueError:
        raise KeyError(f"|{agg} over a non-number {item!r}") from None


def derive(op, values):
    """The value of a "derived" entry from the values of the figures it names; None when one of them is not measured."""
    if any(v is None for v in values):
        return None
    if op not in DERIVATIONS:
        raise ValueError(f"unknown derived op {op}")
    return DERIVATIONS[op](values)


def load_file(root, path):
    """A study file as ("json", object) or ("text", its text), None when it does not exist. `path` is relative to `root`."""
    return _read(os.path.join(root, path))


@functools.cache
def _read(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if path.endswith(".jsonl"):
        return "json", [json.loads(line) for line in text.splitlines() if line.strip()]
    if path.endswith(".json"):
        try:
            return "json", json.loads(text)
        except ValueError:
            return "text", text  # some studies' .json holds a log: its field is then a regular expression
    return "text", text


def is_study_file(root, path, outdir):
    """False for a file the writer made: one inside the report folder, or outside the data folder. A reader must be able to
    check every figure against the study's own files."""
    file = os.path.realpath(os.path.join(root, path))
    return _inside(file, root) and not _inside(file, outdir)


def _inside(file, folder):
    folder = os.path.realpath(folder)
    return file == folder or file.startswith(folder + os.sep)


def precision(entry):
    """The decimals a figure is printed with, counted on its stored value (a "%1" figure is stored as a fraction)."""
    fmt = entry.get("fmt", 2)
    if isinstance(fmt, int):
        return fmt
    if isinstance(fmt, str) and fmt.startswith("%"):
        return int(fmt[1:] or 0) + 2
    return 0


def to_number(value):
    """A number typed as text ("1,234", "12%") as a number; any other value as it is."""
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, str):
        try:
            return float(value.replace(",", "").strip().rstrip("%"))
        except ValueError:
            return value
    return value


def is_number(value):
    return isinstance(value, (int, float))
