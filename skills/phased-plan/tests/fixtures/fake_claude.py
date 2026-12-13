#!/usr/bin/env python3
"""A stand-in for `claude --agent worker "<prompt>"`: does what the phased-plan skill's Worker section says with no
model, then hands off the way mcp__run-agent__next(run=true) does (`run-agent.sh --next <agent> "<prompt>" --run`)."""
import os, re, subprocess, sys
T = os.environ["E2E_DIR"]; PLAN_PY = os.environ["E2E_PLAN_PY"]; S = os.environ["E2E_S"]
argv = sys.argv[1:]
os.environ.pop("RUN_AGENT_FROM", None)
agent = argv[argv.index("--agent") + 1] if "--agent" in argv else "?"
prompt = argv[argv.index("--agent") + 2] if "--agent" in argv and len(argv) > argv.index("--agent") + 2 else ""
def log(s):
    with open(os.path.join(T, "sessions.log"), "a") as f: f.write(s + "\n")
def plan(*a):
    p = subprocess.run([sys.executable, "-I", PLAN_PY, *a], capture_output=True, text=True)
    return p.returncode, p.stdout
log(f"start {agent} {prompt!r} pid={os.getpid()} env_sub={os.environ.get('CLAUDE_CODE_SUBAGENT_MODEL','')}")
def hand_off(agent, prompt):
    """what mcp__run-agent__next does with run true (the server sets RUN_AGENT_FROM from this agent's --agent)"""
    os.environ["RUN_AGENT_FROM"] = os.environ.get("E2E_AGENT", agent)
    if os.environ.get("E2E_VIA") == "mcp":
        log(f"next via mcp: {mcp_next()(agent, prompt, True)!r}")
        return
    r = subprocess.run([S, "--next", agent, prompt, "--run"], capture_output=True, text=True)
    log(f"next rc={r.returncode} out={r.stdout.strip()!r} err={r.stderr.strip()[-300:]!r}")
def mcp_next():
    """the run-agent MCP server's own next(), with a stand-in for the mcp package (no download in the tests)"""
    import importlib.util, types
    fast = types.ModuleType("mcp.server.fastmcp")
    class FastMCP:
        def __init__(self, *a, **k): pass
        def tool(self): return lambda f: f
    fast.FastMCP = FastMCP
    for name in ("mcp", "mcp.server"):
        sys.modules.setdefault(name, types.ModuleType(name))
    sys.modules["mcp.server.fastmcp"] = fast
    path = os.path.join(os.path.dirname(os.path.dirname(S)), "mcp", "server.py")
    spec = importlib.util.spec_from_file_location("run_agent_server", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.next
os.environ["E2E_AGENT"] = agent
m = re.match(r"^phase (\d+)$", prompt)
if agent == "evaluator" and m:
    # a phase look whose every criterion passes: EVAL.md with continue and the Phase line, then the worker, run true
    rc, out = plan("status")
    stamp = re.search(rf"^phase {m.group(1)} .*?: passed (\d{{4}}-\d\d-\d\d \d\d:\d\d) ET", out, re.M).group(1)
    with open(os.path.join("plans", "EVAL.md"), "w") as f:
        f.write(f"# Eval — x\nVerdict: continue\nPhase: {m.group(1)}, checkpoint passed {stamp} ET\n")
    log(f"look at phase {m.group(1)}: continue")
    rc, out = plan("status")   # the Evaluator section: after continue, hand off to the phase status names
    nxt = out.strip().splitlines()[-1]
    k = re.match(r"^next: phase (\d+)$", nxt)
    if k:
        hand_off("worker", f"phase {k.group(1)}")
    else:
        log(f"stop: {nxt}")
    sys.exit(0)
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
if os.environ.get("E2E_FAIL_PHASE") == n:
    # a blocker: record it failed, then hand off with run false, so the user starts the next try
    plan("record", n, "failed", "make: no such file")
else:
    open(os.path.join(T, f"built-{n}"), "w").write("x")
    plan("record", n, "passed", f"built-{n} exists", "--note", f"phase {n} left built-{n}")
rc, out = plan("status")
nxt = out.strip().splitlines()[-1]
log(f"after phase {n}: {nxt}")
m = re.match(r"^next: phase (\d+)$", nxt)
if m and not any(l.startswith("blocked:") for l in out.splitlines()):
    hand_off("worker", f"phase {m.group(1)}")
elif m:
    r = subprocess.run([S, "--next", "worker", f"phase {n}"], capture_output=True, text=True)   # run false
    log(f"stop: {nxt} ({r.stdout.splitlines()[1] if r.stdout else ''})")
else:
    log(f"stop: {nxt}")
