# feature:phased-plans
"""Each phase is built by a fresh worker session that run-agent starts: the hand-off chain run for real in a private
tmux server, with a stand-in `claude` (fixtures/fake_claude.py) that follows the Worker section's steps with no model
and hands off as `mcp__run-agent__next` with run true does (`run-agent.sh --next worker "phase <n>" --run`).
What this cannot show: that a real model follows the skill. That is checked by running it.
Run: uv run pytest skills/phased-plan/tests"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
REPO = SKILL.parent.parent
S = REPO / "skills" / "run-agent" / "scripts" / "run-agent.sh"

pytestmark = pytest.mark.skipif(sys.platform == "win32" or not shutil.which("tmux"),
                                reason="run-agent needs tmux, which Windows Git Bash lacks")


@pytest.fixture
def chain():
    # short and under /tmp: a tmux socket path has a length limit
    t = Path(os.path.realpath(tempfile.mkdtemp(prefix="rap.", dir="/tmp")))
    sock = t / "run-agent-test-phases"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "TMUX", "ANTHROPIC", "RUN_AGENT_"))}
    (t / "home").mkdir()
    (t / "agents").mkdir()
    (t / "bin").mkdir()
    for a, model in (("worker", "sonnet"), ("planner", "fable"), ("evaluator", "opus"), ("helper", "opus")):
        (t / "agents" / f"{a}.md").write_text(f"---\nmodel: {model}\n---\n", encoding="utf-8")
    fake = t / "bin" / "claude"
    shutil.copy(HERE / "fixtures" / "fake_claude.py", fake)
    fake.chmod(0o755)
    env.update(RUN_AGENT_TEST="1", RUN_AGENT_TEST_DIR=str(t), RUN_AGENT_HOME=str(t / "home"), TMUX_TMPDIR=str(t),
               RUN_AGENT_AGENTS_DIR=str(t / "agents"), HOME=str(t / "home"), SHELL="/bin/sh", TERM="xterm-256color",
               PATH=f"{t / 'bin'}{os.pathsep}{env.get('PATH', '')}", E2E_DIR=str(t), E2E_PLAN_PY=str(SKILL / "plan.py"),
               E2E_S=str(S), PYTHONDONTWRITEBYTECODE="1")
    proj = t / "proj"
    (proj / "plans" / "research").mkdir(parents=True)
    (proj / "plans" / "research" / "phase-3-amounts.md").write_text("## Parsing amounts\nx\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(proj)], check=True)

    log = t / "sessions.log"

    def stops():
        return len(re.findall(r"^stop", log.read_text(encoding="utf-8"), re.M)) if log.is_file() else 0

    def start(plan_text=None, agent="worker", prompt="phase 1"):
        """starts `claude --agent <agent> '<prompt>'` in a pane, as the user would, and waits for the chain to stop"""
        if plan_text is not None:
            (proj / "plans" / "PLAN.md").write_text(plan_text, encoding="utf-8")
        before = stops()
        cmd = ["tmux", "-S", str(sock), "new-session" if before == 0 else "new-window", "-d", "-c", str(proj),
               # the shell outlives claude, as a user's does: the pane must still be there when the detached start
               # replaces it 2 s after the hand-off, however slow the machine (a 5 s sleep raced on macOS CI)
               f"claude --agent {agent} '{prompt}'; sleep 120"]
        if before == 0:
            cmd[4:4] = ["-x", "200", "-y", "50"]
        subprocess.run(cmd, env=env, check=True)
        for _ in range(120):
            if stops() > before:
                break
            time.sleep(0.25)
        return log.read_text(encoding="utf-8") if log.is_file() else ""

    start.env, start.sock = env, sock
    yield start, t, proj
    subprocess.run(["tmux", "-S", str(sock), "kill-server"], env=env, capture_output=True)
    shutil.rmtree(t, ignore_errors=True)


def example(look=True):
    text = (SKILL / "example-PLAN.md").read_text(encoding="utf-8")
    return text if look else text.replace("- Stop for a look: yes\n", "")


@pytest.mark.parametrize("via", ["mcp", "bash"])
def test_each_phase_is_built_by_a_fresh_worker_that_the_one_before_starts(chain, via):
    """via mcp: the run-agent MCP server's next(run=True), the worker's first choice; via bash: the fallback"""
    start, t, proj = chain
    if via == "mcp":
        start.env["E2E_VIA"] = "mcp"
    log = start(example(look=False))
    starts = re.findall(r"^start worker '(phase \d)' pid=(\d+) env_sub=(\S*)$", log, re.M)
    assert [s[0] for s in starts] == ["phase 1", "phase 2", "phase 3"], log
    assert len({s[1] for s in starts}) == 3, "each phase must be its own process"
    # the workers run-agent starts get the usage caps a worker always gets (WORKER_ENV)
    assert [s[2] for s in starts[1:]] == ["sonnet", "sonnet"], log
    assert log.rstrip().endswith('stop: next: evaluator "."'), log
    if via == "mcp":
        assert len(re.findall(r"^next via mcp: '.*running in 2 s: /run-agent worker", log, re.M)) == 2, log
    brief3 = (t / "brief-3.txt").read_text(encoding="utf-8")
    assert "## Handed over by earlier phases" in brief3
    assert "phase 1 left built-1" in brief3 and "phase 2 left built-2" in brief3
    assert all((t / f"built-{n}").is_file() for n in (1, 2, 3))


def test_a_phase_the_user_chose_to_look_at_stops_the_chain_for_the_evaluator(chain):
    start, t, proj = chain
    log = start(example(look=True))
    assert re.findall(r"^start worker '(phase \d)'", log, re.M) == ["phase 1"], log
    assert log.rstrip().endswith('stop: next: evaluator "phase 1"'), log
    assert not (t / "built-2").exists()


def test_after_a_look_says_continue_the_evaluator_starts_the_next_phase_s_worker(chain):
    start, t, proj = chain
    start(example(look=True))
    log = start(agent="evaluator", prompt="phase 1")   # the user starts the look they chose
    assert "look at phase 1: continue" in log
    starts = re.findall(r"^start worker '([^']*)' pid=(\d+)", log, re.M)
    assert [s[0] for s in starts] == ["phase 1", "phase 2", "phase 3"], log
    assert len({s[1] for s in starts}) == 3, "each phase must be its own process"
    assert log.rstrip().endswith('stop: next: evaluator "."'), log
    assert all((t / f"built-{n}").is_file() for n in (1, 2, 3))


def test_outside_tmux_the_run_is_not_started_and_the_lines_are_how_the_user_starts_it(chain):
    start, t, proj = chain
    r = subprocess.run([str(S), "--next", "worker", "phase 2", "--run"], capture_output=True, text=True,
                       env=start.env, cwd=proj)
    lines = r.stdout.strip().splitlines()
    assert r.returncode == 0 and lines[1] == '/run-agent worker "phase 2"', r.stdout + r.stderr
    assert lines[-1] == "did not start: the calling session is not inside tmux"


def test_a_start_that_fails_after_the_call_returned_is_logged_and_the_pane_stays(chain):
    start, t, proj = chain
    subprocess.run(["tmux", "-S", str(start.sock), "new-session", "-d", "-x", "200", "-y", "50", "-c", str(proj),
                    f"RUN_AGENT_FROM=worker {S} --next nosuch x --run > {t / 'out.txt'}; sleep 30"],
                   env=start.env, check=True)
    log = t / "home" / "logs" / "next.log"
    for _ in range(60):
        if log.is_file() and "exit " in log.read_text(encoding="utf-8"):
            break
        time.sleep(0.25)
    text = log.read_text(encoding="utf-8")
    assert "next: nosuch" in text and "unknown agent: nosuch" in text and "exit 2" in text, text
    assert "running in 2 s: /run-agent nosuch" in (t / "out.txt").read_text(encoding="utf-8")
    panes = subprocess.run(["tmux", "-S", str(start.sock), "list-panes", "-a", "-F", "#{pane_start_command}"],
                           env=start.env, capture_output=True, text=True).stdout
    assert "--next nosuch x --run" in panes, "the pane that asked keeps running when the start fails: " + panes


def test_a_phase_that_ends_on_a_blocker_waits_for_the_user_instead_of_restarting_itself(chain):
    start, t, proj = chain
    start.env["E2E_FAIL_PHASE"] = "2"
    log = start(example(look=False))
    assert re.findall(r"^start worker '(phase \d)'", log, re.M) == ["phase 1", "phase 2"], log
    assert re.search(r'^stop: next: phase 2 \(/run-agent worker "phase 2"\)$', log, re.M), log
    time.sleep(3)   # a run-true hand-off would have started phase 2 again by now
    assert len(re.findall(r"^start worker", (t / "sessions.log").read_text(encoding="utf-8"), re.M)) == 2
