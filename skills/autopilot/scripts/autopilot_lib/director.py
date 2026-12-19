"""The director's commands: make a run, validate and try its criteria, start it."""

import json
import os
import shutil
import time

from .checks import clean_checkout, passed, run_checks
from .criteria import Invalid, fingerprint, load_criteria, n_phases, write_passes
from .directions import directive_parts, idea
from .files import Refused, append, changed_files, git, git_ok, read
from .runs import find_run, load, next_round, project_root, round_start, save
from .wording import clip, plural

ALLOW_RULE = "Bash(~/.claude/skills/autopilot/scripts/autopilot.sh:*)"


def init(args):
    project = project_root(os.getcwd())
    if not git_ok(project, "rev-parse", "HEAD"):
        raise Refused("refused: this repository has no commit yet; make one first")
    exclude = os.path.join(project, ".git", "info", "exclude")
    excluded = read(exclude)
    if "plans/auto/" not in excluded:
        append(exclude, "plans/auto/\n" if excluded.endswith("\n") or not excluded else "\nplans/auto/\n")
    _refuse_changes(project, "; commit or stash them, then start again")
    source = os.path.abspath(args.from_run) if args.from_run else ""
    items, gallery = _earlier_run(source) if source else ([], [])
    name = f"{time.strftime('%m%d')}-{os.urandom(2).hex()}"
    run = os.path.join(project, "plans", "auto", name)
    os.makedirs(run)
    st = {"run": name, "project": project, "created": time.time(), "round": 1, "builders": 3}
    if not source:
        save(run, st)
        return f"run {name}: created {run}; write DIRECTIVE.md and criteria.json there, then validate"
    shutil.copy(os.path.join(source, "DIRECTIVE.md"), os.path.join(run, "DIRECTIVE.md"))
    write_passes(source, run)
    if os.path.isdir(os.path.join(source, "protected")):
        shutil.copytree(os.path.join(source, "protected"), os.path.join(run, "protected"))
    st["against"] = source
    save(run, st)
    return (
        f"run {name}: created {run} from {source}: its directive, {len(items)} criteria and "
        f"{plural(len(gallery), 'gallery item')}; give every criterion a phase and the directive a section per phase, "
        "then validate"
    )


def _refuse_changes(project, advice=""):
    changed = changed_files(project)
    if changed:
        first = clip(changed[0], 60)
        raise Refused(f"refused: the tree has {len(changed)} uncommitted change(s), first {first}{advice}")


def _earlier_run(source):
    try:
        items, gallery = load_criteria(source)
        if not read(os.path.join(source, "DIRECTIVE.md")).strip():
            raise Invalid("DIRECTIVE.md is missing or empty")
    except Invalid as error:
        raise Refused(f"refused: {source} is not a run folder with a directive and criteria ({error})") from error
    return items, gallery


def validate(args):
    run = find_run(args.run)
    try:
        items, gallery = load_criteria(run, strict=True)
        _check_directive(run, items)
        passing = [item["id"] for item in items if item["passes"]]
        if passing and not load(run).get("base"):
            raise Invalid(f"passes starts false ({', '.join(passing)})")
    except Invalid as error:
        raise Refused(f"criteria: invalid: {error}") from error
    return (
        f"criteria: {len(items)} ok in {plural(n_phases(items), 'phase')}, each with a short line and a check or a "
        f"screen capture; gallery: {len(gallery)} item(s); next: try"
    )


def _check_directive(run, items):
    if not read(os.path.join(run, "DIRECTIVE.md")).strip():
        raise Invalid("DIRECTIVE.md is missing or empty")
    if not idea(run):
        raise Invalid(
            "DIRECTIVE.md quotes none of the user's words; under `## The user's words` the first bullet "
            "is their idea in double quotes (the report prints it as Asked)"
        )
    sections = directive_parts(run)[1]
    missing = [phase for phase in range(1, n_phases(items) + 1) if phase not in sections]
    if missing:
        raise Invalid(f"DIRECTIVE.md has no `## Phase {missing[0]}` section (one per phase: what that phase builds)")


def try_checks(args):
    run = find_run(args.run)
    st = load(run)
    try:
        items, gallery = load_criteria(run, strict=True)
    except Invalid as error:
        raise Refused(f"criteria: invalid: {error}") from error
    with clean_checkout(st, "try", git(st["project"], "rev-parse", "HEAD")) as cwd:
        results = run_checks(run, items, cwd, "try")
    errored = [result for result in results if result["error"]]
    st["tried"] = "" if errored else fingerprint(items, gallery)
    save(run, st)
    if errored:
        which = "; ".join(f"{result['id']} ({clip(result['error'], 90)})" for result in errored)
        raise Refused(f"try: {len(errored)} of {len(results)} checks errored, rewrite them: {which}")
    good = passed(results)
    return (
        f"try: {len(results)} checks ran without an error ({good} already pass, {len(results) - good} fail as the "
        f"work is not built); {_allow_note()}next: start"
    )


def _allow_note():
    """empty when the user's settings allow this script; else the rule to add, because a refused `start` cannot
    print anything itself (the permission check stops the command before the script runs)"""
    for name in ("settings.json", "settings.local.json"):
        try:
            settings = json.loads(read(os.path.join(os.path.expanduser("~"), ".claude", name), "{}"))
        except ValueError:  # comments or a stray comma: claude's to report, and the rule below does no harm
            continue
        rules = settings.get("permissions", {}).get("allow", [])
        if any("autopilot.sh" in rule and rule.startswith("Bash(") for rule in rules):
            return ""
    return f"start is refused until settings.json allows it, allow rule: {ALLOW_RULE} ; "


def _ready_to_start(run, st, args):
    """(criteria, gallery, the branch the run starts from); refused while something is missing"""
    try:
        items, gallery = load_criteria(run, strict=True)
    except Invalid as error:
        raise Refused(f"refused: {error}") from error
    if st.get("tried") != fingerprint(items, gallery):
        raise Refused(
            "refused: run try first; every check has to run once without an error on the criteria as they are now"
        )
    if not 1 <= args.builders <= 5:
        raise Refused(f"refused: {args.builders} builders; the count is 1 to 5")
    if args.session_usd <= 0 or args.rounds < 1:
        raise Refused("refused: the caps are a dollar amount over 0 a session and 1 or more rounds a phase")
    project = st["project"]
    _refuse_changes(project)
    target = git(project, "branch", "--show-current")
    if not target:
        raise Refused("refused: the project is on no branch (detached HEAD)")
    return items, gallery, target


def start(args):
    run = find_run(args.run)
    st = load(run)
    if st.get("base"):
        return f"started: already, {st['builders']} builders from {st['base'][:10]} on {st['target']}; next: worktrees"
    items, gallery, target = _ready_to_start(run, st, args)
    project = st["project"]
    base, phases = git(project, "rev-parse", "HEAD"), n_phases(items)
    st.update(
        builders=args.builders,
        base=base,
        target=target,
        started=time.time(),
        phases=phases,
        round=0,
        caps={"session": args.session_usd, "rounds": args.rounds},
        criteria_sha=fingerprint(items, gallery),
        restarts=0,
    )
    next_round(st, round_start(1, base))
    if args.stall_min:
        st["stall_min"] = args.stall_min
    save(run, st)
    return (
        f"started: run {st['run']}, {plural(args.builders, 'builder')} from {base[:10]} on {target}, "
        f"{plural(phases, 'phase')}, caps ${args.session_usd:g} a session and {plural(args.rounds, 'round')} a phase; "
        "next: hand over to the orchestrator"
    )
