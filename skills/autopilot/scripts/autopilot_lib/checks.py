"""Deciding a build: the criteria's checks and the checkers' tests, run in a clean checkout of its commit."""

import contextlib
import glob
import os
import re
import shlex
import shutil
import time

from .captures import NO_TOOL, capture, phone_shot
from .files import GitFailed, git, read, read_json, read_lines, write_json
from .processes import run_command, served
from .runs import wt
from .settings import WAIT
from .wording import clip, flat, natural


@contextlib.contextmanager
def clean_checkout(st, name, sha):
    """a detached checkout of sha outside the project while the block runs; an earlier one of that name is replaced"""
    path = wt(st, name)
    drop_checkout(st, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for attempt in (1, 2, 3, 4):  # jobs start side by side, and git locks its worktree list for a moment
        try:
            git(st["project"], "worktree", "add", "--detach", path, sha)
            break
        except GitFailed:
            if attempt == 4:
                raise
            time.sleep(0.5 * attempt * WAIT)
    try:
        yield path
    finally:
        drop_checkout(st, name)


def drop_checkout(st, name):
    path = wt(st, name)
    if os.path.isdir(path):
        git(st["project"], "worktree", "remove", "--force", path, check=False)
        shutil.rmtree(path, ignore_errors=True)
    git(st["project"], "worktree", "prune", check=False)


def copy_protected(run, cwd):
    """copy <run>/protected/ (check files the director wrote) over cwd; the number of files copied"""
    source = os.path.join(run, "protected")
    number = sum(len(files) for _, _, files in os.walk(source))
    if number:
        shutil.copytree(source, cwd, dirs_exist_ok=True)
    return number


def run_checks(run, items, cwd, label):
    """run every criterion's check (and screen capture) in cwd; results go to results/<label>.json"""
    folder = os.path.join(run, "results")
    os.makedirs(folder, exist_ok=True)
    results = [_check(run, item, cwd, os.path.join(folder, f"{label}.{item['id']}")) for item in items]
    write_json(os.path.join(folder, f"{label}.json"), results)
    return results


def load_results(run, label):
    """the results run_checks wrote; None when those checks never ran"""
    return read_json(os.path.join(run, "results", f"{label}.json"), None)


def _check(run, item, cwd, base):
    check, screen, serve = (str(item.get(key) or "").strip() for key in ("check", "screen", "serve"))
    result = {"id": item["id"], "exit": 0, "pass": True, "error": "", "tail": "", "seconds": 0}
    result.update(screens=[], screen_error="")
    outfile = f"{base}.txt"
    env = dict(os.environ, AUTOPILOT_RUN_DIR=run)
    begun = time.time()
    with served(serve, screen, cwd, env, f"{outfile}.serve") as unanswered:
        if check:
            result.update(_command_result(check, item.get("model") is True, cwd, env, outfile))
        if screen and result["pass"]:
            result.update(_screen_result(screen, cwd, base, unanswered))
    result["seconds"] = round(time.time() - begun, 1)
    result["output"] = outfile if check else ""
    return result


def _command_result(check, asks_model, cwd, env, outfile):
    # a check that asks a model is run up to 3 times and passes on 2, so one unlucky answer decides nothing
    need, tries = (2, 3) if asks_model else (1, 1)
    good = bad = 0
    while good < need and bad <= tries - need:
        code, error = run_command(check, cwd, env, outfile)
        if code == 0:
            good += 1
        else:
            bad += 1
    result = {"exit": 0 if good >= need else code, "error": error, "tail": last_line(outfile, 200)}
    if asks_model:
        result.update(runs=good + bad, passed_runs=good)
    if code in (126, 127) or (code == 2 and "syntax error" in read(outfile)):
        result["error"] = result["tail"] or f"exit {code}"
    result["pass"] = result["exit"] == 0
    return result


def _screen_result(screen, cwd, base, unanswered):
    if unanswered:
        return {"pass": False, "screen_error": unanswered}
    tool = phone_shot()
    if not tool:
        return {"pass": False, "error": NO_TOOL}
    taken, failure = capture(tool, base, screen, cwd)
    if failure:
        return {"pass": False, "screens": taken, "screen_error": clip(failure.splitlines()[-1], 200)}
    return {"screens": taken}


def last_line(path, room):
    lines = read_lines(path)
    return clip(lines[-1], room) if lines else ""


def checker_tests(run, before):
    """[(name, path)] of the tests the checkers wrote (checker-tests/p<phase>/*.sh) before the time `before`"""
    root = os.path.join(run, "checker-tests")
    tests = []
    for path in sorted(glob.glob(os.path.join(root, "p*", "*.sh")), key=natural):
        with contextlib.suppress(FileNotFoundError):  # another build's checker writes and moves files there meanwhile
            if os.path.getmtime(path) < before:
                tests.append((os.path.relpath(path, root), path))
    return tests


def run_tests(run, tests, cwd, label):
    """run each checker test with bash from the top of cwd; results go to results/<label>.tests.json"""
    if not tests:
        return []
    folder, root = os.path.join(run, "results"), os.path.join(run, "checker-tests")
    os.makedirs(folder, exist_ok=True)
    env = dict(os.environ, AUTOPILOT_RUN_DIR=run)
    results = []
    for number, (name, path) in enumerate(tests, 1):
        outfile = os.path.join(folder, f"{label}.t{number}.txt")
        code, error = run_command(f"bash {shlex.quote(path)}", cwd, env, outfile)
        tail = (error or last_line(outfile, 160)).replace(path, "the test").replace(root, "")
        results.append({"test": name, "behaviour": behaviour(path), "pass": code == 0, "exit": code, "tail": tail})
    write_json(os.path.join(folder, f"{label}.tests.json"), results)
    return results


def behaviour(path):
    """what a checker's test file says it tests: its first comment line, else its file name in words"""
    for line in read(path).splitlines()[:5]:
        if line.startswith("# ") and line[2:].strip():
            return flat(line[2:])
    return " ".join(re.split(r"[-_]+", os.path.splitext(os.path.basename(path))[0]))


def passed(results):
    return sum(1 for result in results if result["pass"])


def why_failed(result):
    return result.get("screen_error") or f"exit {result.get('exit')}"


def failing(results):
    return ", ".join(f"{result['id']} ({why_failed(result)})" for result in results if not result["pass"])


def results_md(items, results):
    by_id = {result["id"]: result for result in results}
    lines = []
    for item in items:
        result = by_id.get(item["id"], {})
        lines.append(f"- {item['id']}: {'pass' if result.get('pass') else 'FAIL'}: {item['text']}")
        if item.get("check"):
            lines += _command_lines(item["check"], result)
        if item.get("screen"):
            taken = ", ".join(result.get("screens") or []) or result.get("screen_error") or "not taken"
            lines.append(f"  screen: {item['screen']}: {taken}")
    return "\n".join(lines)


def _command_lines(check, result):
    said = result.get("tail") or "none"
    lines = [f"  check: `{check}` (exit {result.get('exit')}, {result.get('seconds')} s); last output: {said}"]
    if not result.get("pass") and result.get("output"):
        output = [f"  {line}" for line in read(result["output"]).splitlines()[-40:]]
        lines += ["  output, last lines:", "  ```", *output, "  ```"]
    return lines
