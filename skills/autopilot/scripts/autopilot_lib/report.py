"""The `report` command: the run as phone screens, each opening with its Answer (docs/report-style.md)."""

import dataclasses
import os
import re
import shlex
import shutil
import time

from .captures import NO_TOOL, capture, phone_shot
from .checks import load_results
from .costs import figures
from .criteria import load_criteria
from .directions import idea
from .files import Refused, read_json, read_lines, write
from .findings import best_build, build_says, findings, open_findings
from .layout import (
    PIC_TOP,
    SCREENS_MAX,
    fit,
    page,
    pages,
    phone_screen,
    picture_fit,
)
from .naming import Names
from .runs import find_run, job_file, job_says, kept_in, load, phase_of, save, stopped_phase
from .settings import SHORT_MAX
from .survey import absorb
from .the_run import earlier_figures, run_phases, the_run
from .tried import directions_tried
from .wording import count, flat, money, plural


@dataclasses.dataclass
class Screen:
    """one phone screen; every line is a full sentence"""

    title: str
    answer: str  # the one sentence it opens with, made from the run's data
    lines: list = dataclasses.field(default_factory=list)
    after: list = dataclasses.field(default_factory=list)  # sentences under the picture
    look: str = ""  # ok, bad or ''
    picture: str = ""
    picture_height: float = 0  # css px of the picture to show
    sources: list = dataclasses.field(default_factory=list)  # files and builders' ids, for the comment under the text


class Subject:
    """what the screens are made from: the run, and the build that speaks for it (the kept one, else the last round's
    best; k is 0 when none was checked)"""

    def __init__(self, run, st):
        self.run, self.st = run, st
        self.items, gallery = load_criteria(run)
        for item in self.items:  # the report names a check by its short title and has no other name for it
            if not flat(item.get("short") or ""):
                raise Refused(
                    f"report: {item['id']} has no short in criteria.json (the title the report prints for a check, "
                    f"{SHORT_MAX} characters at most)"
                )
        self.rnd = st.get("round", 1)
        self.target = st.get("target", "main")
        self.has_kept = bool(st.get("kept_sha"))
        kept = st.get("kept") or kept_in(run, self.rnd)
        self.k = int(kept[1:]) if kept else best_build(run, st, self.rnd)
        self.names = Names(run, st, self.items)
        self.banner = phone_screen.bar_h(os.path.basename(st["project"]))
        label = f"main.r{self.rnd}" if st.get("merged") else f"b{self.k}.r{self.rnd}"
        self.results_file = f"results/{label}.json"
        good = {result["id"] for result in load_results(run, label) or [] if result["pass"]}
        self.failed = [item for item in self.items if item["id"] not in good]
        self.passed = [item for item in self.items if item["id"] in good]
        self.gallery = self._gallery(gallery) if self.has_kept else []
        self.findings = findings(run, self.k, self.rnd) if self.k else {"carried": [], "new": []}
        self.open = open_findings(self.findings)
        self.not_done = self._not_done()

    def _gallery(self, items):
        """the gallery items as the gallery job left them"""
        nothing = [dict(item, pictures=[], error="the gallery was not captured") for item in items]
        return read_json(os.path.join(self.run, "gallery", "gallery.json"), nothing)

    def _not_done(self):
        """how many lines of NOTDONE.md are about this build or the whole run"""
        lines = read_lines(os.path.join(self.run, "NOTDONE.md"))
        writers = [re.match(r"- \[[^\]]*\] (\S+): ", line) for line in lines]
        return sum(1 for who in writers if who and who[1] in ("orchestrator", f"b{self.k}"))

    def key(self):
        """which builder is which in the last phase, as a source line"""
        return [self.names.key(phase_of(self.st, self.rnd))] if self.st.get("rounds") else []

    def screens(self, title, answer, lines, look="", sources=(), tail=(), room=0, more=None):
        """the lines as screens of one title, each opening with the same Answer"""
        if room:
            split = fit(title, answer, lines, room, more, self.banner, tail)
        else:
            split = pages(title, answer, [*lines, *tail], self.banner)
        return [Screen(name, answer, part, look=look, sources=list(sources)) for name, part in split]


def screens(subject, now, earlier):
    """the app; one per gallery item; "Directions tried" per phase; the checks; the open notes; the run"""
    run, st = subject.run, subject.st
    shown = _app(subject) + _gallery_screens(subject)
    phases = run_phases(st)
    for phase in phases:
        answer, lines, sources = directions_tried(run, st, phase, subject.names)
        several = len(phases) > 1 or (st.get("phases") or 1) > 1
        title = f"Directions tried, phase {phase}" if several else "Directions tried"
        shown += subject.screens(title, answer, lines, sources=sources)
    answer, lines = the_run(run, st, subject.names, now, earlier)
    last = subject.screens("The run", answer, lines, sources=["logs/", "state.json", *subject.key()])
    left = SCREENS_MAX - len(shown) - len(last)
    checks = _checks(subject, max(1, left - 1))
    return shown + checks + _open_notes(subject, max(1, left - len(checks))) + last


def _app(subject):
    """what was asked for, the start command and where the app stands"""
    asked = idea(subject.run)
    if not asked:
        raise Refused(
            "report: DIRECTIVE.md quotes none of the user's words (the first bullet under `## The user's words`, in "
            "double quotes)"
        )
    total, good = len(subject.items), len(subject.passed)
    checks = f"{f'all {total}' if good == total else f'{good} of {total}'} checks pass"
    start = flat(build_says(subject.run, subject.k, subject.rnd).get("start") or "") if subject.k else ""
    lines = [f'You asked for this: "{asked}".']
    if subject.has_kept:
        if not start:
            what = os.path.relpath(job_file(subject.run, f"b{subject.k}", subject.rnd, "what.json"), subject.run)
            raise Refused(f'report: the kept build recorded no start command ({what}: {{"what": ..., "start": ...}})')
        lines.append(f'The command that starts it is "{start}".')
        answer = _answer_kept(subject, checks)
    else:
        if start:
            lines.append(f'The command that starts the version that came closest is "{start}".')
        if subject.k:
            lines.append(f"On the version that came closest, {checks}.")
        answer = _answer_none_kept(subject)
    without = sum(1 for item in subject.gallery if not item["pictures"])
    if without:
        lines.append(f"No picture could be taken of {plural(without, 'output')}.")
    clean = subject.has_kept and not (subject.failed or without or subject.open or subject.not_done)
    sources = ["DIRECTIVE.md", subject.results_file, "state.json"]
    return subject.screens("The app", answer, lines, "ok" if clean else "bad", sources)


def _answer_kept(subject, checks):
    target = subject.target
    if subject.st.get("merged"):
        return f"The app is built and on {target}, and {checks}."
    why = job_says(subject.run, "m", subject.rnd, "why")
    if why:
        is_undone = job_says(subject.run, "m", subject.rnd, "done").startswith("undone")
        return f"The app is built{f' but not on {target}:' if is_undone else ', but'} {why}."
    return f"The app is built and waits for your yes to go on {target}; {checks}."


def _answer_none_kept(subject):
    stopped, capped = stopped_phase(subject.run, subject.st), subject.st.get("capped")
    if stopped:
        return (
            f"No version was kept: the run stopped in phase {stopped} because its builders' directions were twice not "
            "different."
        )
    if capped:
        return f"No version was kept: the run stopped at its round limit in phase {capped}."
    return f"No version passed every check with nothing open, so nothing is on {subject.target}."


def _gallery_screens(subject):
    """per item its title, the sentence naming its input, then the real output down to the last whole line that fits"""
    shown = []
    for number, item in enumerate(subject.gallery, 1):
        title, given = subject.names.scrub(item["title"]), flat(item["input"])
        screen = Screen(title, "", sources=[f"gallery item {number}, gallery/index.html"])
        shown.append(screen)
        if not item["pictures"]:
            screen.answer = f'Given "{given}", the app\'s output could not be captured.'
            continue
        screen.answer = f'Given "{given}", the app produced this.'
        heading = phone_screen.title_h(title) + phone_screen.ans_h(screen.answer)
        room = phone_screen.SCREEN_H - subject.banner - heading - PIC_TOP
        screen.picture = item["pictures"][0]
        screen.picture_height, goes_on = picture_fit(item["pictures"], room)
        if goes_on:
            screen.after = [f"The output goes on below this screen; gallery item {number} has all of it."]
    return shown


def _checks(subject, room):
    """what was checked, by the short titles"""
    failed = [subject.names.scrub(item["short"]) for item in subject.failed]
    good = [subject.names.scrub(item["short"]) for item in subject.passed]
    total = len(subject.items)
    lines = [f'"{title}" failed.' for title in failed] + [f'"{title}" passed.' for title in good]
    if not subject.k:
        answer, lines = "No check ran, because no version was built and checked.", []
    elif failed:
        more = f" and {len(failed) - 3} more" if len(failed) > 3 else ""
        answer = f"{len(failed)} of {total} checks failed: {', '.join(failed[:3])}{more}."
    else:
        answer = f"All {total} checks passed."
    return subject.screens(
        "What was checked",
        answer,
        lines,
        "bad" if failed else "",
        [subject.results_file, "criteria.json"],
        room=room,
        more=lambda n: f"The other {plural(n, 'check is', 'checks are')} in criteria.json.",
    )


def _open_notes(subject, room):
    """what is open on the build, and what its checker left with the builder's reason: the titles, then counts"""
    scrub = subject.names.scrub
    lines = []
    for finding in subject.open:
        if not finding.get("untitled"):
            kind = "note" if finding["kind"] == "note" else "finding"
            lines.append(f'"{scrub(finding["title"])}" is an open {kind} of the checker.')
    lines += [
        f'The builder left "{scrub(finding["title"])}" as it is and gave its reason.'
        for finding in subject.findings["carried"]
        if finding["state"] == "left"
    ]
    counts = []
    untitled = sum(1 for finding in subject.open if finding.get("untitled"))
    if untitled:
        counts.append(f"Without a title: {plural(untitled, 'open problem')}.")
    if subject.not_done:
        counts.append(f"NOTDONE.md has {plural(subject.not_done, 'line')} on what was not done.")
    answer = "No problems are open."
    if subject.open:
        which = "kept version" if subject.has_kept else "version that came closest"
        answer = f"{plural(len(subject.open), 'problem is', 'problems are')} still open on the {which}."
    return subject.screens(
        "Open notes",
        answer,
        lines,
        "bad" if subject.open or counts else "",
        [f"findings/b{subject.k}.r{subject.rnd}.json", "NOTDONE.md", *subject.key()],
        tail=counts,
        room=room,
        more=lambda n: f"The findings file has {n} more.",
    )


def report(args):
    run = find_run(args.run)
    st = absorb(run, load(run))
    tool = phone_shot()
    if not tool:
        raise Refused(f"report: {NO_TOOL}, no screens made")
    if args.against:
        if not os.path.isfile(os.path.join(args.against, "state.json")):
            raise Refused(f"report: {args.against} is not a run folder (no state.json)")
        st["against"] = os.path.abspath(args.against)
    now = figures(run, st)
    shown = screens(Subject(run, st), now, earlier_figures(run, st.get("against"), figures))
    name = os.path.basename(st["project"])
    pictures, wrong = _draw(tool, os.path.join(run, "report"), name, shown)
    write(os.path.join(run, "report", "screens.txt"), "\n".join(pictures) + "\n")
    write(os.path.join(run, "REPORT.md"), _markdown(name, shown))
    st["figures"] = now
    if any(st.get(key) for key in ("kept_sha", "capped", "stopped")):
        st.setdefault("reported_at", time.time())
        st["reported"] = True
        if not st.get("merged") and st.get("kept_sha"):
            st["waited"] = True  # the report went out with the merge still waiting for the user's yes
    save(run, st)
    if wrong:
        raise Refused(
            f"report: {len(shown)} screens, but not one picture 780 px wide and at most {2 * phone_screen.SCREEN_H} tall: "
            f"{', '.join(wrong)}"
        )
    return (
        f"report: {len(shown)} screens, each 780 px wide and as tall as its lines (list in report/screens.txt), text "
        f"in REPORT.md; {money(now['dollars'])}, {count(now['tokens'])} tokens; next: cleanup"
    )


def _draw(tool, folder, name, shown):
    """(the screens' pictures, what is wrong with those that are not one phone screen)"""
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    pictures, wrong = [], []
    for number, screen in enumerate(shown, 1):
        base = os.path.join(folder, f"{number:02d}")
        write(f"{base}.html", page(name, number, len(shown), screen))
        taken, failure = capture(tool, base, f"html {shlex.quote(base)}.html", folder)
        if failure:
            raise Refused(f"report: no picture of screen {number}: {flat(failure)[-300:]}")
        if os.path.exists(f"{base}.cuts.json"):  # measured for pictures that are cut, which these are not
            os.remove(f"{base}.cuts.json")
        pictures.append(taken[0])
        width, height = phone_screen.png_size(taken[0])
        if len(taken) != 1 or width != 780 or height > 2 * phone_screen.SCREEN_H:
            parts = f" in {len(taken)} parts" if len(taken) != 1 else ""
            wrong.append(f"{os.path.basename(taken[0])} {width}x{height}{parts}")
    return pictures, wrong


def _markdown(name, shown):
    """REPORT.md: a screen is its picture alone, starting a phone part of its own; its title, Answer and sentences are
    text in a comment, and the files behind them and the builders' ids in a second comment"""
    parts = [
        f"<!-- {_in_comment(name)}: each screen is a picture; its title, Answer and sentences are the comment over it, "
        "then a comment with the files behind it and the builders' ids (docs/report-style.md) -->\n"
    ]
    for number, screen in enumerate(shown, 1):
        sentences = "".join(f"- {_in_comment(line)}\n" for line in screen.lines + screen.after)
        parts.append(
            f"<!-- part -->\n<!-- {number} of {len(shown)}: {_in_comment(screen.title)}\n"
            f"**Answer:** {_in_comment(screen.answer)}\n{sentences}-->\n"
            f"<!-- src: {_in_comment('; '.join(screen.sources))} -->\n![screen {number}](report/{number:02d}.png)\n"
        )
    return "\n".join(parts)


def _in_comment(text):
    """text that cannot end the comment it is written into"""
    return text.replace("-->", "--&gt;")
