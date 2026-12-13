# feature:phased-plans
"""The planner, worker and evaluator reach the phased-plan skill, and the skill names only what plan.py does.
Run: uv run pytest skills/phased-plan/tests"""
import importlib.util
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
REPO = SKILL.parent.parent
SKILL_MD = SKILL / "SKILL.md"
AGENTS = {a: REPO / "agents" / f"{a}.md" for a in ("planner", "worker", "evaluator")}


def load_plan():
    spec = importlib.util.spec_from_file_location("plan", SKILL / "plan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def flat(path):
    """The file's text with its line breaks and runs of spaces as one space, so a wrapped sentence still matches."""
    return re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\b.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert m, f"no ## {heading}"
    return m.group(1)


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path.name} opens with no frontmatter"
    return dict(re.findall(r"^([a-z-]+): (.*)$", m.group(1), re.M))


def test_the_skill_is_named_after_its_folder_and_says_when_to_load_it():
    fm = frontmatter(SKILL_MD)
    assert fm["name"] == "phased-plan"
    assert fm["description"].startswith("Load when plans/PLAN.md has a `## Phases` section")
    assert len(fm["description"]) < 400


def test_the_planner_worker_and_evaluator_each_send_a_phased_plan_to_the_skill():
    for name, path in AGENTS.items():
        text = flat(path)
        # the worker reads only its own steps, so a fresh session per phase loads less
        # and so does a phase look's evaluator
        own = {"worker": "worker-steps.md", "evaluator": "evaluator-steps.md"}.get(name, "SKILL.md")
        assert f"`skills/phased-plan/{own}`" in text, f"{name} does not name the skill's file"
        assert (SKILL / own).is_file()
        section_name = {"planner": "Planner", "worker": "Worker", "evaluator": "Evaluator"}[name]
        if own == "SKILL.md":
            assert f"{section_name} section" in text, f"{name} is not sent to the skill's {section_name} section"
        else:   # the skill's own section points to the steps file, so a reader of SKILL.md finds them
            assert f"`{own}`" in section(SKILL_MD.read_text(encoding="utf-8"), section_name)


def test_the_planner_keeps_a_large_ask_in_one_plan():
    text = flat(AGENTS["planner"])
    assert "A large ask stays one `plans/PLAN.md`" in text
    assert "No implementation, phases or timelines" not in text
    assert "phases only as the `phased-plan` skill says" in text


def test_every_plan_py_command_the_skill_and_agents_name_is_one_plan_py_offers():
    plan = load_plan()
    src = (SKILL / "plan.py").read_text(encoding="utf-8")
    offered = set(re.findall(r'sub\.add_parser\("([a-z]+)"\)|common\(sub\.add_parser\("([a-z]+)"\)\)', src))
    offered = {a or b for a, b in offered}
    assert offered == {"check", "status", "brief", "record"}
    named = set()
    for f in [SKILL_MD, SKILL / "worker-steps.md", *AGENTS.values()]:
        named |= set(re.findall(r"plan\.py ([a-z]+)", f.read_text(encoding="utf-8")))
    assert named, "nothing names a plan.py command"
    assert named <= offered, f"named but not offered: {named - offered}"
    assert offered <= set(re.findall(r"plan\.py ([a-z]+)", SKILL_MD.read_text(encoding="utf-8")))
    assert callable(plan.main)


def test_the_phase_fields_in_the_skill_are_the_ones_plan_py_reads():
    plan = load_plan()
    block = re.search(r"```\n## Phases\n(.*?)```", SKILL_MD.read_text(encoding="utf-8"), re.S)
    assert block, "the skill shows no ## Phases block"
    fields = [f.lower() for f in re.findall(r"^- ([A-Za-z ]+):", block.group(1), re.M)]
    assert fields == plan.FIELDS


def test_every_next_step_status_prints_is_one_the_skill_says_what_to_do_with():
    """The `next:` lines come from next_step(); the skill's Worker section and the worker prompt act on each."""
    src = (SKILL / "plan.py").read_text(encoding="utf-8")
    body = "".join(re.search(rf"def {f}\(.*?(?=\ndef )", src, re.S).group(0) for f in ("look_step", "next_step"))
    returns = re.findall(r"return f?'([^']*)'|return f?\"([^\"]*)\"", body)
    kinds = sorted({re.sub(r"\{[^}]*\}", "<n>", a or b) for a, b in returns})
    assert kinds == sorted([
        'evaluator "."', 'evaluator "phase <n>"', 'evaluator "phase <n> phone"', 'phase <n>', 'done: plans/EVAL.md says ship',
        'phase <n>: fix what plans/EVAL.md lists, then record its checkpoint again',
        'planner "Replan based on plans/EVAL.md"', 'planner "phase <n>"',
    ])
    flat_worker = flat(SKILL / "worker-steps.md")   # the skill's Worker section, the one file a phase's worker reads
    assert "build nothing; hand off to that agent with the prompt it names" in flat_worker
    assert f"`next: {load_plan().FINAL_FIX}`" in flat_worker
    for k in ('evaluator "."', 'evaluator "phase <n>"', 'evaluator "phase <n> phone"', 'next: phase <n>', 'planner "phase <n>"', "starts with `done:`",
              'fix what plans/EVAL.md lists, then record its checkpoint again', "When status exits 1"):
        assert k in flat_worker, f"the worker's steps do not act on: {k}"
    assert "`worker-steps.md`" in section(SKILL_MD.read_text(encoding="utf-8"), "Worker")
    worker_md = flat(AGENTS["worker"])
    for k in ('`phase <n>`', '`evaluator "phase <n>"`', '`planner "phase <n>"`'):
        assert k in worker_md, f"the worker prompt gives no final message for: {k}"


def test_the_phase_line_the_evaluator_writes_is_the_one_status_reads(tmp_path):
    plan = load_plan()
    ev = flat(AGENTS["evaluator"])
    assert "Phase: <n>, checkpoint passed <YYYY-MM-DD HH:MM> ET" in ev
    assert "Phase: <n>, checkpoint passed <YYYY-MM-DD HH:MM> ET" in flat(SKILL_MD)
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "EVAL.md").write_text(
        "# Eval — 2026-12-13 — x\nVerdict: continue\nPhase: 2, checkpoint passed 2026-12-13 15:04 ET\n", encoding="utf-8")

    class P:
        path = tmp_path / "plans" / "PLAN.md"
    assert plan.read_eval(P) == ("continue", 2, "2026-12-13 15:04")


def test_the_worker_section_uses_none_of_the_words_the_worker_may_not_end_on():
    """worker.md lists phrases that make a message not final; the skill's own final messages must not use them."""
    worker_md = AGENTS["worker"].read_text(encoding="utf-8")
    banned = re.search(r'Any other message\s*\((.*?)\) is not a final message', worker_md, re.S).group(1)
    phrases = [p for p in re.findall(r'"([^"]+)"', banned)]
    assert "not started" in phrases
    for text in (section(SKILL_MD.read_text(encoding="utf-8"), "Worker"),
                 (SKILL / "worker-steps.md").read_text(encoding="utf-8")):
        worker = re.sub(r"\s+", " ", text)
        for p in phrases:
            assert p not in worker, f"the worker's steps say {p!r}, which worker.md calls not final"


def _launch():
    spec = importlib.util.spec_from_file_location("launch", REPO / "skills/run-agent/scripts/launch.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("agent,prompt,want", [
    ("evaluator", "phase 2", "Next, look at phase 2 with the evaluator here:"),
    ("evaluator", "phase 2 phone", "Next, look at phase 2 with the evaluator on your phone:"),
    ("evaluator", "phone", "Next, check this work with the evaluator on your phone:"),
    ("evaluator", ".", "Next, check this work with the evaluator here:"),
    ("planner", "phase 3", "Next, research phase 3 with the planner here:"),
    ("planner", "Replan based on plans/EVAL.md", "Next, after reading this eval, replan here:"),
])
def test_the_closing_next_step_names_the_phase(agent, prompt, want):
    print("case:", agent, prompt)
    assert _launch().next_sentence(agent, prompt, "worker") == want


@pytest.mark.parametrize("prompt,run,want", [
    ("phase 1", False, "Next, once the plan looks right, start phase 1's worker here:"),   # a new plan: the user looks first
    ("phase 3", False, "Next, once the plan looks right, start phase 3's worker here:"),   # a replan of a half-built plan
    ("phase 3", True, "Next, a fresh worker builds phase 3 here:"),   # a research pass hands on to the waiting phase
])
def test_the_planner_s_next_step_for_a_phase_worker(prompt, run, want):
    assert _launch().next_sentence("worker", prompt, "planner", run) == want


def test_each_phase_hands_off_to_a_fresh_worker_that_run_agent_starts():
    """Jet's point of the feature: a fresh session per phase, started through run-agent, not one long run."""
    worker = flat(SKILL / "worker-steps.md")
    assert "This session builds one phase" in worker
    assert "`run` is true for `phase <n>` (agent `worker`)" in worker
    assert "`run` stays false for `evaluator \"phase <n>\"`" in worker   # a look or the final evaluation waits for the user
    assert "in the same turn" not in worker and "one run" not in worker
    # the pane is replaced 2 s after the call, so it is the session's last action
    assert "call `mcp__run-agent__next` as the last thing you do" in worker
    assert "one phase per session" in flat(AGENTS["worker"])
    assert "one turn" not in flat(AGENTS["worker"])
    planner_pass = re.sub(r"\s+", " ", SKILL_MD.read_text(encoding="utf-8"))
    assert "prompt `phase <n>`, run true" in planner_pass
    tools = re.search(r"^tools: (.*)$", AGENTS["worker"].read_text(encoding="utf-8"), re.M).group(1)
    assert "mcp__run-agent__*" in tools


def test_the_next_session_starts_in_the_calling_claude_s_folder_not_the_shell_s(monkeypatch, tmp_path, capsys):
    """the Bash fallback runs in whatever folder the Bash tool has cd'd to; the next worker must start at the project root"""
    launch = _launch()
    root, sub = tmp_path / "proj", tmp_path / "proj" / "web"
    sub.mkdir(parents=True)
    monkeypatch.chdir(sub)
    monkeypatch.setenv("RUN_AGENT_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(launch, "claude_environ", lambda: {"PWD": str(root), "TMUX": "/tmp/t,1,0", "TMUX_PANE": "%7"})
    monkeypatch.setattr(launch, "from_agent", lambda: "worker")
    seen = {}
    monkeypatch.setattr(launch.subprocess, "Popen", lambda args, **kw: seen.update(kw, args=args))
    assert launch.start_next('worker "phase 2"') == 0
    assert seen["cwd"] == str(root) and seen["env"]["PWD"] == str(root)
    assert "running in 2 s" in capsys.readouterr().out


def test_a_prompt_with_double_quotes_is_not_cut_short(monkeypatch, capsys):
    launch = _launch()
    monkeypatch.setattr(launch, "claude_argv", lambda: [])
    assert launch.next_line(["worker", 'phase 2 "the swap one"']) == 0
    assert "/run-agent worker \"phase 2 'the swap one'\"" in capsys.readouterr().out


def test_the_prompt_status_gives_for_a_failing_plan_is_one_the_planner_knows():
    """status sends a plan that fails check back to the planner; a planner that read it as a new ask would archive
    the plan and drop the built phases"""
    src = (SKILL / "plan.py").read_text(encoding="utf-8")
    prompt = re.search(r'next: planner "([^"]+)"', src).group(1)
    assert f"`{prompt}`" in flat(AGENTS["planner"])
    assert f"`{prompt}`" in flat(SKILL_MD)
