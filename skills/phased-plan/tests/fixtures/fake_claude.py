#!/usr/bin/env python3
"""A stand-in for `claude --agent worker "<prompt>"`: does what the phased-plan skill's Worker section says with no
model, then hands off the way mcp__run-agent__next(run=true) does (`run-agent.sh --relaunch '<line>'`)."""
import os, re, subprocess, sys
T = os.environ["E2E_DIR"]; PLAN_PY = os.environ["E2E_PLAN_PY"]; S = os.environ["E2E_S"]
argv = sys.argv[1:]
agent = argv[argv.index("--agent") + 1] if "--agent" in argv else "?"
prompt = argv[argv.index("--agent") + 2] if "--agent" in argv and len(argv) > argv.index("--agent") + 2 else ""
def log(s):
    with open(os.path.join(T, "sessions.log"), "a") as f: f.write(s + "\n")
def plan(*a):
    p = subprocess.run([sys.executable, "-I", PLAN_PY, *a], capture_output=True, text=True)
    return p.returncode, p.stdout
log(f"start {agent} {prompt!r} pid={os.getpid()} env_sub={os.environ.get('CLAUDE_CODE_SUBAGENT_MODEL','')}")
if agent != "worker":
    log(f"stop at {agent} {prompt!r}"); sys.exit(0)
rc, out = plan("status")
nxt = out.strip().splitlines()[-1]
m = re.match(r"^next: phase (\d+)$", nxt)
if not m:
    log(f"stop: {nxt}"); sys.exit(0)
n = m.group(1)
rc, brief = plan("brief", n)
open(os.path.join(T, f"brief-{n}.txt"), "w").write(brief)
open(os.path.join(T, f"built-{n}"), "w").write("x")
plan("record", n, "passed", f"built-{n} exists", "--note", f"phase {n} left built-{n}")
rc, out = plan("status")
nxt = out.strip().splitlines()[-1]
log(f"after phase {n}: {nxt}")
m = re.match(r"^next: phase (\d+)$", nxt)
if m:
    os.environ["RUN_AGENT_FROM"] = "worker"
    r = subprocess.run([S, "--relaunch", f'worker "phase {m.group(1)}"'], capture_output=True, text=True)
    log(f"relaunch rc={r.returncode} out={r.stdout.strip()!r} err={r.stderr.strip()[-300:]!r}")
else:
    log(f"stop: {nxt}")
