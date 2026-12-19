"""The job that decides one build: its commands in a clean checkout, then, when they all pass, a checker session."""

import contextlib
import os
import re

from .checks import checker_tests, clean_checkout, copy_protected, failing, passed, results_md, run_checks, run_tests
from .claude import at_cost_cap, at_work, note, run_claude
from .criteria import upto
from .files import read, write, write_json
from .findings import build_says, check_file, finding_of, findings_file, open_findings
from .runs import caps, done_commit, phase_round, round_rec, seed_of
from .wording import flat, plural, same


def check_build(job, items):
    run, st, k, rnd = job.run, job.st, job.k, job.rnd
    rec = round_rec(st, rnd)
    sha = done_commit(run, k, rnd)
    label = f"b{k}.r{rnd}"
    items = upto(items, job.phase)
    carried = [dict(finding, state="open", reason="") for finding in rec.get("carried") or []]
    with contextlib.ExitStack() as stack:
        with at_work(job.log):
            cwd = stack.enter_context(clean_checkout(st, f"c{k}", sha))
            copied = copy_protected(run, cwd)
            over = f", {plural(copied, 'protected file')} copied over it" if copied else ""
            note(f"k{k}: checks of b{k} at {sha[:10]} in a clean checkout {cwd}{over}")
            results = run_checks(run, items, cwd, label)
            tests = run_tests(run, checker_tests(run, float(rec.get("at") or 0)), cwd, label)
        new = _settle_tests(carried, tests)
        summary = results_md(items, results)
        report = (
            f"# Check of b{k}, phase {job.phase}, round {phase_round(st, rnd)}, commit {sha[:10]}\n\n"
            f"## Commands, run in a clean checkout\n\n{summary}\n{_tests_md(tests)}"
        )
        if passed(results) < len(results):
            # a failed command decides it; the checker session is kept for builds whose commands all pass
            verdict = "fail"
            write(check_file(run, k, rnd), f"{report}\nverdict: fail ({failing(results)})\n")
        else:
            said, verdict = _ask_checker(job, _checker_prompt(job, sha, summary, carried, cwd), cwd)
            if not verdict:
                note(f"k{k}: the checker gave no verdict line")
                return
            write(check_file(run, k, rnd), f"{report}\n## Checker\n\n{said.strip()}\n")
            new += _said_by_checker(said, verdict, carried)
    found = {"carried": carried, "new": new}
    write_json(findings_file(run, k, rnd, "json"), found)
    number = len(open_findings(found))
    job.finish("fail" if verdict == "fail" else f"open {number}" if number else "pass")


def _settle_tests(carried, tests):
    """mark the carried findings that a checker's test decides; the findings of the tests that fail here first"""
    new = []
    for test in tests:
        known = next((c for c in carried if c.get("kind") == "test" and same(c["title"], test["behaviour"])), None)
        if known:
            known["state"] = "fixed" if test["pass"] else "open"
        elif not test["pass"]:
            detail = (
                f"a test the checker wrote for this behaviour fails here (exit {test['exit']}): "
                f"{test['tail'] or 'no output'}"
            )
            new.append({"title": test["behaviour"], "kind": "test", "detail": detail})
    return new


def _tests_md(tests):
    if not tests:
        return ""
    bad = "".join(f"\n- FAIL: {test['behaviour']}" for test in tests if not test["pass"])
    return f"\n## The checkers' tests\n\n{passed(tests)} of {len(tests)} pass{bad}\n"


def _checker_prompt(job, sha, summary, carried, cwd):
    run, st, phase = job.run, job.st, job.phase
    says = build_says(run, job.k, job.rnd)
    base = st["base"][:10]
    prompt = (
        f"Run {st['run']}: check build b{job.k}, phase {phase} of {st.get('phases') or phase}, round "
        f"{phase_round(st, job.rnd)}. This folder is a clean checkout of its commit {sha[:10]}; the run started from "
        f"{base} (`git diff {base} HEAD` is the whole change) and this round from {seed_of(st, job.rnd)[:10]}.\n\n"
        f"## Directive\n\n{read(os.path.join(run, 'DIRECTIVE.md')).strip()}\n\n"
        f"## Criteria of phases 1 to {phase} and what their commands gave here\n\n{summary}\n\n"
        f"## What the builder says it built\n\n- What: {says.get('what') or 'not given'}\n"
        f"- Start command: `{says.get('start') or 'not given'}`\n\n"
        f"## Your tests\n\nWrite them to {os.path.join(run, 'checker-tests', f'p{phase}')}/ (this phase is p{phase}).\n"
    )
    back = "".join(f"carried: {c['title']} | {c['detail']}\n" for c in carried if c.get("kind") != "test")
    if back:
        answers = read(os.path.join(cwd, "ANSWERS.md")).strip()[:6000] or "none"
        prompt += f"\n## Findings sent back to the builder\n\n{back}\n## The build's ANSWERS.md\n\n{answers}\n"
    return prompt


def _ask_checker(job, prompt, cwd):
    """(what the checker said, its verdict: pass, fail, or '' when it gave none)"""
    said, result = run_claude(job, "checker", prompt, cwd)
    said = said or ""
    verdicts = re.findall(r"(?mi)^\W*verdict:\s*(pass|fail)\b", said)
    if not verdicts and at_cost_cap(result):
        cap = f"${caps(job.st)[0]:g}"
        said += (
            f"\nfinding: Checker stopped at the cost cap | the checker's session ended at {cap} before a verdict"
            "\nverdict: fail"
        )
        return said, "fail"
    return said, verdicts[-1].lower() if verdicts else ""


def _said_by_checker(said, verdict, carried):
    """the checker's new findings and notes; its word on each finding that went back is put into `carried`"""
    new = [finding_of(line, word) for word in ("finding", "note") for line in _labelled(said, word)]
    for word in ("fixed", "left", "open"):
        for line in _labelled(said, word):
            title, _, reason = line.partition(" | ")
            if word == "left" and not reason.strip():
                continue
            _settle(carried, title, word, flat(reason))
    if verdict == "fail" and not new and not any(finding["state"] == "open" for finding in carried):
        new.append(finding_of(flat(said) or "the checker failed the build and gave no reason", "finding"))
    return new


def _settle(carried, title, state, reason):
    for finding in carried:
        if finding.get("kind") != "test" and same(finding["title"], title):
            finding["state"], finding["reason"] = state, reason


def _labelled(said, word):
    """the checker's lines that start with `<word>:`, without the label"""
    lines = (re.match(rf"(?i)^\W*{word}:\s*(.+)$", line) for line in said.splitlines())
    return [line.group(1).strip() for line in lines if line]
