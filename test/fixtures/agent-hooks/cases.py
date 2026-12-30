"""cases.py <wait.py> <agents folder> <scratch folder>   the made-up hook calls of test/agents.bats, in this one process.

The worker's hook (<wait.py>) and the researcher's (the one researcher.md names) are loaded once, and each
case goes through the hook's own `main`: its JSON on stdin, what it prints read back. A python start a call was 5 of
the test's 6 seconds. Prints `ok <n> calls`, or the first case that fails.
"""

import collections
import contextlib
import importlib.util
import io
import json
import os
import re
import sys
import time
from pathlib import Path

WAIT, AGENTS, W = (Path(word) for word in sys.argv[1:4])
calls = 0


def loaded(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def said(module, text: str) -> str:
    """What the hook prints for this stdin."""
    global calls
    calls += 1
    out = io.StringIO()
    stdin = sys.stdin
    sys.stdin = io.StringIO(text)
    try:
        with contextlib.redirect_stdout(out), contextlib.suppress(SystemExit):
            module.main()
    finally:
        sys.stdin = stdin
    return out.getvalue()


def check(passed: bool, why: str) -> None:
    if not passed:
        sys.exit(f"FAIL {why}")


# why: branch agents/researcher/lookups.py:main (the count hook researcher.md names counts a failed call, not a Write)
os.environ["RESEARCHER_LOOKUPS_DIR"] = str(W / "lookups")
named = re.search(r"researcher/[a-z]+\.py", (AGENTS / "researcher.md").read_text(encoding="utf-8"))
lookups = loaded(AGENTS / named[0])
counted = ""
for event, tool in (
    ("PostToolUse", "Bash"),
    ("PostToolUseFailure", "Bash"),
    ("PostToolUse", "Write"),
    ("PostToolUse", "Read"),
):
    counted += said(lookups, f'{{"hook_event_name":"{event}","tool_name":"{tool}","session_id":"s","agent_id":"a"}}')
check(
    re.findall(r"look-ups used [0-9]*", counted) == ["look-ups used 1", "look-ups used 2", "look-ups used 3"],
    f"the researcher's count: {counted}",
)

# why: branch agents/worker/wait.py:reminder (the worker's hook reminds after a long or sleeping foreground Bash call, and only then)
check("worker/wait.py" in (AGENTS / "worker.md").read_text(encoding="utf-8"), "agents/worker.md names no wait hook")
os.environ["WORKER_ALLOWANCE_DIR"] = str(W / "allowance")
(W / "proj/plans").mkdir(parents=True)
PLAN = W / "proj/plans/PLAN.md"
PROJ = json.dumps(str(W / "proj"))  # quoted as Claude Code quotes it: a Windows path is full of backslashes
wait = loaded(WAIT)


def hook(event: str, rest: str) -> str:
    """hook <event> <rest of the JSON after tool_input's opening>: what wait.py prints for this made-up call"""
    return said(
        wait, f'{{"hook_event_name":"{event}","tool_name":"Bash","session_id":"s","cwd":{PROJ},"tool_input":{rest}}}'
    )


def before(command: str) -> str:
    return hook("PreToolUse", '{"command":"' + command + '"}')


reminded = []
for event, rest in (
    ("PostToolUse", '{"command":"make test"},"duration_ms":95000'),
    ("PostToolUseFailure", '{"command":"make test"},"duration_ms":95000'),
    ("PostToolUse", '{"command":"sleep 30; cat log"},"duration_ms":30000'),
    ("PostToolUse", '{"command":"ls"},"duration_ms":200'),
    ("PostToolUse", '{"command":"sleep 300","run_in_background":true},"duration_ms":5'),
    ("PostToolUse", '{"command":"sleep 300"},"duration_ms":300000,"agent_id":"a1"'),
    ("PostToolUse", "{"),
):
    reminded.append(len(re.findall(f'"{event}", "additionalContext": ".*worker reminder: ', hook(event, rest))))
check(reminded == [1, 1, 1, 0, 0, 0, 0], f"reminders: {reminded}")

# why: branch agents/worker/wait.py:Round.count (the clock after a long command, in the foreground and behind)
behind = W / "behind.out"
behind.write_text("x\n[exited with code 0]\n", encoding="utf-8")
os.utime(behind, (time.time() + 150,) * 2)
clock = hook(
    "PostToolUse",
    '{"command":"./sim.sh","run_in_background":true},"duration_ms":5,'
    f'"tool_response":{{"backgroundTaskId":"b1","backgroundOutputPath":{json.dumps(str(behind))}}}',
)
clock += hook("PostToolUse", '{"command":"ls"},"duration_ms":200')
check(
    re.search(
        r"the background run `\./sim\.sh` took 1[45][0-9] s; this round.s long commands have used 3[34][0-9] s of the "
        r"3600 s check allowance, 32[56][0-9] s left",
        clock,
    ),
    f"the clock: {clock}",
)

# why: branch agents/worker/wait.py:Round.refusal (a spent allowance refuses a command that was long before, with the clock's figures)
allowed = before("make test")
check(not allowed, f"refused under the allowance of 3,600 s: {allowed}")
PLAN.write_text("Check allowance: 5 min\n", encoding="utf-8")
used = re.search(r"have used [0-9]* s", clock)[0]
refused = before("echo x > f; make test 2>&1 | tail")
for part in (
    '"permissionDecision": "deny"',
    "nothing in this command ran",
    f"{used} of the 300 s check allowance, 0 s left",
):
    check(part in refused, f"the refusal lacks: {part}\n{refused}")

# why: bug EVAL 2026-12-29 (a long script with new arguments started at a spent allowance; then the guard stopped quick work)
PLAN.write_text("Check allowance: 60 min\n", encoding="utf-8")
# one call of 100 s: a written file, an edit, a build and a slow run; then the slow run by itself
SEVERAL = (
    r"cat > a.sh <<EOF\n#!/bin/bash\n./step.sh\nEOF\npython3 - <<EOF\nx = 1\nEOF\n"
    "./build.sh; N=9 ./play.sh one 90 out/one --before r1"
)
hook("PostToolUse", '{"command":"' + SEVERAL + '"},"duration_ms":100000')
hook("PostToolUse", '{"command":"N=9 ./play.sh one 90 out/one --before r1"},"duration_ms":100000')
PLAN.write_text("Check allowance: 5 min\n", encoding="utf-8")
for quick in (
    r"cat > b.sh <<EOF\n#!/bin/bash\n./step.sh\n./play.sh one 90 out/one\nEOF",
    r"python3 - <<EOF\nx = 1\nEOF",
    "./build.sh",
    "./step.sh",
    "./play.sh --help",
    "./play.sh one 10 out/one",
    "N=1 ./play.sh one 90 out/one",
):
    check(not before(quick), f"quick work was refused at a spent allowance: {quick}")
for slow in (SEVERAL, "./play.sh two 90 out/two", r"out=\"$(N=9 ./play.sh two 90 out/two | tail)\""):
    check('"deny"' in before(slow), f"a slow run started at a spent allowance: {slow}")
check(
    re.search(r"play\.sh. took up to 100 s with other arguments", before("./play.sh two 90 out/two")),
    "the refusal does not say why",
)
with PLAN.open("a", encoding="utf-8") as plan:
    plan.write("User-asked run: make test\n")
passed = []
for command in ("make other", "sleep 120", "git fetch", "make test"):
    before(command)
    after = hook("PostToolUse", '{"command":"' + command + '"},"duration_ms":120000')
    passed += re.findall("check allowance: that command took 120 s", after)
check(len(passed) == 1, f"counted: {passed}")  # make other: new, so it ran and was counted
log = (W / "allowance/s.log").read_text(encoding="utf-8")
outcomes = dict(collections.Counter(re.findall(r'"outcome": "([a-z ]*)"', log)))
check(outcomes == {"counted": 6, "not counted": 3, "refused": 5}, f"the log's outcomes: {outcomes}")


def prompt(text: str) -> None:
    said(wait, f'{{"hook_event_name":"UserPromptSubmit","session_id":"s","cwd":{PROJ},"prompt":"{text}"}}')


# why: branch agents/worker/wait.py:Round.new_times (a test run that left a test over its aim is followed by a line
# naming it, once; a run with none over is followed by nothing)
(W / "proj/test/results").mkdir(parents=True)
(W / "proj/test/limits.txt").write_text("test 12\naim_test 1   # where a test sits\naim_run 10\n", encoding="utf-8")
TIMES = W / "proj/test/results/last-times.tsv"
STATE = "load 0.20 per core, AC power, Low Power Mode off: quiet"


def test_run(rows: str, seconds: str) -> str:
    """what the hook says after a made-up test/run that wrote these times"""
    TIMES.write_text(f"# 1798560000\t{seconds}\t{STATE}; 900 processes\tall\n{rows}", encoding="utf-8")
    os.utime(TIMES, (time.time() + calls,) * 2)  # each run's file is newer than the one before
    return hook("PostToolUse", '{"command":"test/run --all"},"duration_ms":9000')


over = test_run("3000\t40\ttest/a.bats\ta slow one\n200\t9\ttest/a.bats\ta quick one\n", "12.5")
for part in (
    f"test aim: `a slow one` took 3.0 s, over its aim of 1 s ({STATE})",
    f"test aim: the run took 12.5 s, over its aim of 10 s ({STATE})",
    "An aim is where a test is expected to sit",
):
    check(part in over, f"the aim warning lacks: {part}\n{over}")
check("a quick one" not in over, f"a test under its aim is named: {over}")
check(not hook("PostToolUse", '{"command":"ls"},"duration_ms":200'), "the same test run was warned about twice")
many = test_run("".join(f"{2000 + n}\t-\ttest/a.bats\tslow {n}\n" for n in range(7)), "9.0")
check("`slow 6` took 2.0 s" in many and "and 2 more" in many and "slow 1`" not in many, f"seven over the aim: {many}")
check("the run took" not in many, f"a run under its aim is named: {many}")
check(not test_run("900\t9\ttest/a.bats\ta quick one\n", "4.0"), "a run with nothing over an aim got a line")

prompt("<task-notification>done")
check('"deny"' in before("make other"), "a task notification gave a new allowance")
prompt("go on")
check(not before("make other"), "a typed prompt started no new round")
print(f"ok {calls} calls")
