"""The report's last screen, "The run": cost and time, and what each part of the system did."""

import glob
import os

from .checks import load_results, passed
from .files import read_json
from .findings import findings, lead_of
from .runs import builders, dropped, job_says, load, phase_of, phase_rounds, round_rec, stopped_phase
from .wording import count, et, listing, money, plural, span

PARTS = ("directions", "phase seed", "findings send-back", "checker tests", "reseed", "judge", "merge wait", "caps")


def earlier_figures(run, against, figures):
    """what this run is compared with: the figures of the run folder `against`, else the project's baseline.json"""
    if against and os.path.isfile(os.path.join(against, "state.json")):
        return figures(against, load(against))
    return read_json(os.path.join(os.path.dirname(run), "baseline.json"), {})


def the_run(run, st, names, now, earlier):
    """(the Answer, the sentences) from this run's figures and an earlier run's"""

    def was(key, shown):
        return f" (the earlier run: {shown(earlier[key])})" if key in earlier else ""

    rounds = st.get("rounds") or []
    ended_early = stopped_phase(run, st) or st.get("capped")
    # the Answer holds the cost and the whole time; they stand again below only beside an earlier run's
    lines = []
    if ended_early or was("dollars", money):
        lines.append(f"It cost {money(now['dollars'])}{was('dollars', money)}.")
    lines += [
        f"It used {count(now['tokens'])} tokens{was('tokens', count)}.",
        f"Asking you took {span(now['asking_s'])}{was('asking_s', span)}.",
        f"Waiting for the first builder took {span(now['waiting_s'])}{was('waiting_s', span)}.",
        f"The work took {span(now['working_s'])}{was('working_s', span)}.",
    ]
    if ended_early or was("wall_s", span):
        lines.append(f"The whole run took {span(now['wall_s'])}{was('wall_s', span)}.")
    if st.get("created") and st.get("finished"):
        lines.append(f"It began at {et(st['created'])} and ended at {et(st['finished'])}.")
    lines.append(
        f"The run started {plural(now['started'], 'builder session')} and kept {plural(now['kept'], 'version')}."
    )
    if rounds:
        lines += _what_happened(run, st, names)
    lines.append(
        "The cost leaves out the director, orchestrator and evaluator sessions and the live checks' model calls."
    )
    return _answer(run, st, now), lines


def _answer(run, st, now):
    stopped = stopped_phase(run, st)
    if stopped:
        return (
            f"The run stopped in phase {stopped} because the directions written for its builders were twice not "
            "different, and it kept no version."
        )
    if st.get("capped"):
        return f"The run stopped at its round limit in phase {st['capped']} and kept no version."
    phases, rounds = len(run_phases(st)), len(st.get("rounds") or [])
    return (
        f"The run took {span(now['wall_s'])} and cost {money(now['dollars'])} over {plural(phases, 'phase')} and "
        f"{plural(rounds, 'round')}."
    )


def run_phases(st):
    return sorted({rec["phase"] for rec in st.get("rounds") or []})


def _what_happened(run, st, names):
    lines = []
    for phase in run_phases(st):
        lines += _phase_lines(run, st, phase, names)
    lines.append(_findings_line(run, st))
    judged = _number(run, "jobs", "j.r*.pid")
    if judged:
        lines.append(f"The judge compared versions {plural(judged, 'time')}.")
    else:
        lines.append("No judge ran, because no round had two versions to compare.")
    return [*lines, _merge_line(run, st), _idle_line(run, st, judged)]


def _number(run, *pattern):
    return len(glob.glob(os.path.join(run, *pattern)))


def _phase_lines(run, st, phase, names):
    rounds = phase_rounds(st, phase)
    best = lead_of(run, st, rounds[-1])
    outcome = f"and {names.builder(phase, best)}'s version came out best" if best else "and no version was checked"
    lines = [f"Phase {phase} took {plural(len(rounds), 'round')}, {outcome}."]
    aside = [f"{names.builder(phase, k)}'s ({_score(run, k, rounds[-1])})" for k in builders(st) if k != best]
    if aside:
        lines.append(f"In phase {phase} the other versions were set aside: {listing(aside)}.")
    for number, rnd in enumerate(rounds[1:], 2):
        seed = round_rec(st, rnd).get("from")
        if seed:
            lines.append(
                f"Round {number} of phase {phase} went on from {names.builder(phase, int(seed[1:]))}'s version."
            )
    return lines


def _score(run, k, rnd):
    results = load_results(run, f"b{k}.r{rnd}")
    if results is None:
        return "dropped" if dropped(run, k, rnd) else "not checked"
    return f"{passed(results)} of {len(results)} checks"


def _findings_line(run, st):
    """the problems found along the builds each round went on from"""
    new, carried = 0, []
    for rnd in range(1, len(st["rounds"]) + 1):
        k = lead_of(run, st, rnd)
        if k:
            found = findings(run, k, rnd)
            new += len(found["new"])
            carried += [finding["state"] for finding in found["carried"]]
    fixed, left = carried.count("fixed"), carried.count("left")
    return (
        f"On the versions kept, the checkers found {plural(new, 'problem')}: {fixed} fixed, {left} left with the "
        f"builder's reason, {max(0, new - fixed - left)} still open."
    )


def _merge_line(run, st):
    if st.get("merged"):
        return f"The kept version is merged, and {st['target']} is at {st['merged'][:10]}."
    if not st.get("kept_sha"):
        return "Nothing was merged."
    if job_says(run, "m", st["round"], "done").startswith("undone"):
        return "The merge was undone because a check failed after it."
    return "The merge waits for your yes."


def _idle_line(run, st, judged):
    """the parts of the system this run did not exercise"""
    rounds = st["rounds"]
    in_phase = [number for number in range(2, len(rounds) + 1) if phase_of(st, number) == phase_of(st, number - 1)]
    caps_given = [path for path in glob.glob(os.path.join(run, "jobs", "*.cap")) if os.path.getsize(path)]
    used = {
        "directions": _number(run, "jobs", "d.r*.pid"),
        "phase seed": len(run_phases(st)) > 1,
        "findings send-back": any(rec.get("carried") for rec in rounds),
        "checker tests": _number(run, "results", "b*.r*.tests.json"),
        "reseed": any(round_rec(st, number).get("from") for number in in_phase),
        "judge": judged,
        "merge wait": st.get("kept_sha") and (not st.get("merged") or st.get("waited")),
        "caps": caps_given or st.get("capped"),
    }
    idle = [part for part in PARTS if not used[part]]
    if not idle:
        return "This run exercised every part of the system."
    return f"This run did not exercise these parts of the system: {', '.join(idle)}."
