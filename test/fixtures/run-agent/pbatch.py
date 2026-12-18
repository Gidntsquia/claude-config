# argv: <run-agent scripts dir> <p|t> <reset overrides json>; stdin: the case list, one `<typed>\t<expected>` a line
# (a line break inside <typed> is written `\n`). The cases of pcases and tcases (test/helpers/run-agent.bash) after
# the first, in one python process: parse.py is imported once and its main() answers each case, where a process per
# case started bash, python and the checker for each. Prints `case: <typed>` before a case and, for the first one
# that differs, what pcheck.py prints; exit 1 then. The first list of a file still sends its first case through run-agent.sh.
# What parse.py asks other programs (the agents there are, the git root: 10 of a case's 14 ms) is asked once per list:
# the cases only read, so nothing they ask about changes between them.
import contextlib, datetime, io, json, shlex, subprocess, sys, zoneinfo
sys.path.insert(0, sys.argv[1])
import parse

BASE = {"agent":"worker","agent_ok":True,"prompt":".","dir":"","dir_state":"","flags":"","confirm":0,"at":"","at_text":"",
        "at_shown":"","until":"","until_shown":"","reset":"","reset_shown":"","corrections":[],"unsure":[],"dry":0,
        "dir_typed":"","command":"claude --agent worker \".\" --name \"worker: repo (sonnet)\"","run":"S worker ."}

RUN, ASKED = subprocess.run, {}


def ask(args, **how):
    key = (tuple(args), tuple(sorted((k, repr(v)) for k, v in how.items())))
    if key not in ASKED:
        ASKED[key] = RUN(args, **how)
    return ASKED[key]


subprocess.run = ask


def answer(typed):
    said = io.StringIO()
    argv = sys.argv
    sys.argv = ["parse.py", typed]
    try:
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            parse.main()
    except SystemExit:
        pass
    finally:
        sys.argv = argv
    return said.getvalue()


def differs(got_text, over):  # pcheck.py
    try:
        got = json.loads(got_text)
    except Exception as e:  # noqa: BLE001
        return ["not JSON: " + str(e)]
    want = dict(BASE); want.update(over)
    if "model_default" not in over:
        want["model_default"] = "" if "--model" in want.get("flags", "") or not want.get("agent") else \
            {"worker": "sonnet", "planner": "fable", "evaluator": "opus"}.get(want["agent"], "sonnet")
    return ["%s: got %r want %r" % (k, got.get(k), want.get(k)) for k in sorted(set(got) | set(want)) if got.get(k) != want.get(k)]


def later(expected, reset):  # ra_tcase and tover.py
    f = [x.strip() for x in expected.split("|")] + ["", "", ""]
    when, text, derive, extra = f[0], f[1], f[2], json.loads("|".join(x for x in f[3:] if x) or "{}")
    if len(when) == 16 and when[4] == "-" and when[13] == ":":
        when = datetime.datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=zoneinfo.ZoneInfo("America/New_York")).timestamp()
    at = int(when)
    shown = "%s (%s, %s)" % (parse.fmt_et(at), derive or text, parse.fmt_in(at))
    run = "S worker . --at %d --at-text %s" % (at, shlex.quote(text))
    if derive:
        run += " --at-shown '%s'" % shown
    tail = extra.pop("_run", "")
    if tail:
        run += " " + tail
    over = {"at": at, "at_text": text, "at_shown": shown, "run": run}
    over.update(reset)
    over.update(extra)
    return over


def main():
    kind, reset = sys.argv[2], json.loads(sys.argv[3])
    for line in sys.stdin.read().splitlines():
        typed, expected = line.split("\t", 1)
        print("case: " + typed, flush=True)
        real = typed.replace("\\n", "\n")
        over = later(expected, reset) if kind == "t" else json.loads(expected)
        diff = differs(answer(real), over)
        if diff:
            print("--parse " + real)
            print("\n".join(diff))
            return 1
    return 0


sys.exit(main())
