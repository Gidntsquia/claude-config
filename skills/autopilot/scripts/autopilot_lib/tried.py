"""The report's "Directions tried": what each builder of a phase was to do, what was kept, what only one of them had."""

import os
import re
from itertools import chain, repeat

from .directions import direction
from .files import git, read, read_lines
from .findings import findings
from .runs import builders, done_commit, kept_in, phase_rounds, stopped_phase
from .wording import cap, listing, plural, same, sentence

CODE_EXTENSIONS = set(
    """py js mjs cjs ts tsx jsx sh bash rb go rs java kt c h cc cpp hpp cs php pl lua swift html htm css scss vue svelte
sql""".split()
)


def directions_tried(run, st, phase, names):
    """(the Answer, the sentences, the sources) of one phase"""
    rounds = phase_rounds(st, phase)
    kept = kept_in(run, rounds[-1])
    lines = []
    for k in builders(st):
        way = direction(run, phase, k)
        who = cap(names.builder(phase, k))
        if way:
            lines.append(f"{who} had this direction: {sentence(names.scrub(way['direction'], phase))}")
        else:
            lines.append(f"{who} had no direction.")
    sources = [f"directions/p{phase}/b1.md to b{st['builders']}.md"]
    if kept:
        sources.append(f"judge/r{rounds[-1]}/JUDGE.md")
        lines += _why_kept(run, phase, rounds, names.builder(phase, int(kept[1:])), names)
    lines += _only_ones(run, st, phase, rounds[0], names)
    sources += [f"findings/b<k>.r{rounds[0]}.json", f"results/b<k>.r{rounds[0]}.files.txt", names.key(phase)]
    return _answer(run, st, phase, kept, names), lines, sources


def _answer(run, st, phase, kept, names):
    if kept:
        return f"{cap(names.builder(phase, int(kept[1:])))}'s version was kept in phase {phase}."
    if stopped_phase(run, st) == phase:
        return (
            f"No version was kept in phase {phase}, because the directions written for its builders were twice not "
            "different."
        )
    if st.get("capped") == phase:
        return f"No version was kept in phase {phase}, because the run stopped at its round limit."
    return f"No version is kept in phase {phase} yet."


def _why_kept(run, phase, rounds, who, names):
    text = read(os.path.join(run, "judge", f"r{rounds[-1]}", "JUDGE.md"))
    reasons = " ".join(sentence(reason) for reason in re.findall(r"(?m)^reason:\s*(\S.*)$", text))
    lines = [f"The version was kept in round {len(rounds)} of the phase."] if len(rounds) > 1 else []
    if "## The judge's comparison" not in text:
        lines.append("It was the only version with no failed check and no open problem, so no judge compared it.")
    elif reasons:
        lines.append(f'The judge kept {who}\'s version and said: "{names.scrub(reasons, phase)}"')
    else:
        lines.append(f"The judge kept {who}'s version and wrote no reason.")
    return lines


def _only_ones(run, st, phase, rnd, names):
    """per builder what only it had: the problems only its checker raised and the files only its first-round version
    changed; for one that had neither, its count of code files or lines when no other matches it"""
    raised = {k: findings(run, k, rnd)["new"] for k in builders(st)}
    files = {k: [path for path in _changed(run, k, rnd) if not _compiled(path)] for k in builders(st)}
    code = {k: _code_lines(st, done_commit(run, k, rnd), files[k]) for k in builders(st)}
    lines = []
    for k in builders(st):
        who = names.builder(phase, k)
        problems = [names.scrub(title, phase) for title in _only_raised(raised, k)]
        what = [f'"{title}"' for title in problems]
        blank = sum(1 for finding in raised[k] if finding.get("untitled"))
        if blank:
            what.append(f"{plural(blank, 'problem')} without a title")
        others = {path for j in files if j != k for path in files[j]}
        only = _by_folder([path for path in files[k] if path not in others])
        if what:
            lines.append(f"Only {who}'s checker raised {listing(what)}.")
        if only:
            shown = [names.scrub(path, phase) for path in only[:4]]
            if len(only) > 4:
                shown.append(f"{len(only) - 4} more")
            lines.append(f"Only {who}'s first version changed {listing(shown)}.")
        if not what and not only:
            shape = _code_shape(phase, k, code, names)
            lines.append(names.scrub(shape, phase) if shape else f"{cap(who)}'s version had nothing only it had.")
    return lines


def _only_raised(raised, k):
    """the titles of build k's findings that no other build has"""
    others = [f["title"] for j, found in raised.items() if j != k for f in found if not f.get("untitled")]
    titles = [finding["title"] for finding in raised[k] if not finding.get("untitled")]
    return [title for title in titles if not any(same(title, other) for other in others)]


def _changed(run, k, rnd):
    """the files build k changed since the round's start, as `finish` recorded them"""
    return read_lines(os.path.join(run, "results", f"b{k}.r{rnd}.files.txt"))


def _compiled(path):
    """a file a run of the code writes by itself (bytecode, a cache), left out of what a version is said to have"""
    return "__pycache__/" in path or path.endswith((".pyc", ".pyo", ".class", ".o"))


def _code_lines(st, sha, files):
    """[(path, lines)] of the code files among `files` that are there at the commit"""
    if not sha:
        return []
    # -z: a path in another script is given as it is
    there = git(st["project"], "ls-tree", "-r", "-z", "--name-only", sha, check=False).split("\0")
    counted = git(st["project"], "grep", "-a", "-c", "-z", "", sha, check=False)
    lines = {
        path.removeprefix(f"{sha}:"): int(number) for path, number in re.findall(r"([^\0]+)\0(\d+)(?:\n|$)", counted)
    }
    code = [path for path in files if os.path.splitext(path)[1][1:].lower() in CODE_EXTENSIONS]
    return [(path, lines.get(path, 0)) for path in code if path in there]


def _by_folder(files):
    """files with three or more in one folder shown as that folder and its count, in first-seen order"""
    folders = [os.path.dirname(path) for path in files]
    shown = []
    for path, folder in zip(files, folders):
        number = folders.count(folder)
        shown.append(f"{folder}/ ({number} files)" if folder and number >= 3 else path)
    return list(dict.fromkeys(shown))


def _code_shape(phase, k, code, names):
    """the sentence that tells build k apart by its count of code files or of lines; '' when another build matches it"""
    files = {j: len(counted) for j, counted in code.items()}
    lines = {j: sum(number for _, number in counted) for j, counted in code.items()}

    def alone(counts, extreme):
        values = list(counts.values())
        return counts[k] == extreme(values) and values.count(counts[k]) == 1

    others = [
        f"{names.builder(phase, j)}'s{verb} {plural(files[j], 'code file')} with {plural(lines[j], 'line')}"
        for j, verb in zip((j for j in code if j != k), chain([" had"], repeat("")))
    ]
    rest = f"; {listing(others)}" if others else ""
    size, length = plural(files[k], "code file"), plural(lines[k], "line")
    if alone(files, min) and files[k] == 0:
        had = "changed no code file"
    elif alone(files, min) and files[k] == 1:
        had = f"kept all its code in one file, {code[k][0][0]} with {length}"
    elif alone(files, min):
        had = f"had as few as {size}, with {length}"
    elif alone(files, max):
        had = f"had as many as {size}, with {length}"
    elif alone(lines, min):
        had = f"had as few as {length} of code"
    elif alone(lines, max):
        had = f"had as many as {length} of code"
    else:
        return ""
    return f"Only {names.builder(phase, k)}'s first version {had}{rest}."
