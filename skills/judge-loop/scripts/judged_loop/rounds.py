"""`cand` and `round`: three candidates built from the kept best, the lowest kept when it beats it."""

import re
import time

from judged_loop.faults import log_faults, write_faults
from judged_loop.files import Stop, now_et, one_line, paths_in, pieces_of, score_text
from judged_loop.judges import JudgedSet, judge_sets
from judged_loop.kept import confirm_pass, follow_up, kept_record, passed_line

CANDIDATES = 3  # a round, so one round can tell three changes apart


def ready(loop, who):
    """(state, None) once the check, the prompts and the kept best's score agree, or (state, the line that ends the
    call): passed, or stopped at the time limit."""
    state = loop.need_state(who)
    kept = state["kept"]
    if state.get("passed"):
        return state, passed_line(state)
    if loop.is_over(state):
        return state, f"stopped: time limit, kept best {kept['sha']} score {score_text(kept['score'])}"
    loop.need_check(who)
    if kept["hashes"] != loop.hashes():
        raise Stop(
            f"{who}: the kept best was scored under other prompts, references or Wanted: run baseline to score it again"
        )
    return state, None


def add_candidate(loop, number, fault, change):
    """The working tree as candidate `number` of this round: commit it on its own branch, run Capture, return to the
    kept best."""
    state, end = ready(loop, "cand")
    if end:
        return end
    round_number = state["round"]
    if state.get("pending"):
        raise Stop("cand: the kept best scored 0 and waits for its second judging: run round")
    if str(number) in state["cands"]:
        raise Stop(f"cand: round {round_number} already has candidate {number}")
    if loop.branch() != state["home"]:
        raise Stop(f"cand: candidates are built on {state['home']}, from the kept best")

    entry = build_candidate(loop, state, number, fault, change)
    state["cands"][str(number)] = entry
    loop.save(state)
    line = f"round {round_number} candidate {number}: {entry['sha']} on {entry['branch']}; "
    if entry["crash"]:
        return f"{line}CRASH: {entry['crash']}"
    if not loop.judged:
        return f"{line}metric score {score_text(entry['score'])}"
    files = len(paths_in(pieces_of(loop.path(entry["dir"], "out"))))
    return f"{line}captured {files} file(s) in plans/loop/{entry['dir']}/out"


def build_candidate(loop, state, number, fault, change):
    """Commit and capture it; what the state keeps of it."""
    round_number = state["round"]
    branch = f"loop/r{round_number}-c{number}"
    folder = f"round-{round_number}/cand-{number}"
    subject = f"Loop round {round_number} candidate {number}: {one_line(change)[:200]}"
    said = commit_on(loop, branch, state["home"], subject)
    score = None
    try:
        sha = committed(said) or loop.head()
        error = loop.capture(loop.path(folder, "out"))
        if not error and not loop.judged:
            score, error = loop.metric()
    finally:
        loop.git("checkout", "-q", "-f", state["home"])
    return {
        "sha": sha,
        "branch": branch,
        "fault": fault,
        "change": change,
        "crash": error,
        "dir": folder,
        "score": score,
    }


def committed(said):
    """The short commit id in what `git commit` prints first, `[<branch> <id>] <subject>`, or None."""
    found = re.match(r"\[\S+ ([0-9a-f]{4,40})\] ", said)
    return found and found[1]


def commit_on(loop, branch, home, subject):
    loop.git("checkout", "-q", "-B", branch)
    try:
        loop.git("add", "-A")
        return loop.git("commit", "--allow-empty", "-m", subject)
    except Stop:
        loop.git("checkout", "-q", home)  # without -f: the work that was not committed comes along
        raise


def run_round(loop):
    state, end = ready(loop, "round")
    if end:
        return end
    number = state["round"]
    candidates = state["cands"]
    if state.get("pending") and not candidates:
        clause = confirm_pass(loop, state)
        write_faults(loop, state["kept"])
        loop.save(state)
        return f"round {number - 1}: {clause}"
    if len(candidates) != CANDIDATES:
        raise Stop(f"round: round {number} has {len(candidates)} of {CANDIDATES} candidates: build the rest with cand")

    costs = score_candidates(loop, state) if loop.judged else {}
    best, line = keep_best(loop, state)
    hashes = loop.hashes()
    for key in sorted(candidates, key=int):
        add_result_row(loop, number, key, candidates[key], key == best, costs.get(key, (0.0, None)), hashes)
    if best:
        winner = candidates[best]
        state["kept"] = kept_record(winner["sha"], winner["score"], winner["dir"], hashes)
    state["round"] = number + 1
    state["cands"] = {}
    state["ends"][str(number)] = time.time()
    loop.save(state)
    line = f"round {number}: {line}"
    try:
        line += follow_up(loop, state, number, is_new=bool(best))
    except Stop as e:
        raise Stop(f"{line}; {e.line}", e.code) from e
    loop.save(state)
    return line


def score_candidates(loop, state):
    """Judge every candidate that was captured and put its score in the state: {candidate: (cost, time)}."""
    number = state["round"]
    captured = [key for key, candidate in sorted(state["cands"].items()) if not candidate["crash"]]
    folders = [loop.path(state["cands"][key]["dir"]) for key in captured]
    sets = [JudgedSet(pieces_of(f"{folder}/out"), folder) for folder in folders]
    results = dict(zip(captured, judge_sets(loop, sets)))
    failed = [f"candidate {key}: {result['error']}" for key, result in results.items() if result["error"]]
    if failed:
        raise Stop(f"round {number}: not judged: {'; '.join(failed)[:400]}: run round again (judged sets are kept)")
    for key, result in results.items():
        state["cands"][key]["score"] = result["score"]
        if not result.get("reused"):
            log_faults(loop, f"{number}.{key}", result)
    return {key: (result["cost"], result["time"]) for key, result in results.items()}


def keep_best(loop, state):
    """Move git to the lowest candidate if it beats the kept best and the guard passes on it: (its key or None, what
    happened)."""
    kept = state["kept"]
    was = score_text(kept["score"])
    candidates = state["cands"]
    captured = [key for key, candidate in sorted(candidates.items()) if not candidate["crash"]]
    lowest = min(captured, key=lambda key: candidates[key]["score"], default=None)
    if not lowest or candidates[lowest]["score"] >= kept["score"]:
        return None, f"no candidate beat the kept best {kept['sha']} score {was}; all discarded"

    winner = candidates[lowest]
    score = score_text(winner["score"])
    loop.git("checkout", "-q", "-f", winner["branch"])
    try:
        code, _, _ = loop.run(loop.section.guard)
    finally:
        loop.git("checkout", "-q", "-f", state["home"])
    if code:
        return None, (
            f"candidate {lowest} scored {score}, below the kept best's {was}, but the "
            f"guard failed (exit {code}); all discarded, git stays on {kept['sha']}"
        )
    merge = loop.try_git("merge", "--ff-only", "-q", winner["branch"])
    if merge.returncode:
        why = one_line(merge.stderr)[-160:]
        raise Stop(f"round {state['round']}: could not move {state['home']} to {winner['branch']}: {why}")
    return lowest, f"kept candidate {lowest} {winner['sha']} score {score} (was {was})"


def add_result_row(loop, number, key, candidate, is_kept, judging, hashes):
    cost, judged_at = judging
    crash = candidate["crash"]
    loop.add_row(
        round=number,
        cand=key,
        commit=candidate["sha"],
        score="crash" if crash else score_text(candidate["score"]),
        verdict="keep" if is_kept else "discard",
        cost=f"{cost:.2f}",
        time=judged_at or now_et(),
        prompt=hashes["prompt"],
        filter=hashes["filter"],
        fault=candidate["fault"] + (f" [crash: {crash}]" if crash else ""),
        change=candidate["change"],
        dir=candidate["dir"],
    )
