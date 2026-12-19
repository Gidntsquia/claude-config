"""The PASS and FAIL lines, in the order the checks ran."""

fails = []
out_lines = []


def ok(name, message=""):
    out_lines.append(f"PASS {name}" + (f": {message}" if message else ""))


def bad(name, message):
    fails.append(name)
    out_lines.append(f"FAIL {name}: {message}")


def settle(name, problems, passed, shown=None):
    """FAIL with the first `shown` problems (all of them by default), PASS with `passed` when there are none."""
    if problems:
        bad(name, "; ".join(problems[:shown]))
    else:
        ok(name, passed)
