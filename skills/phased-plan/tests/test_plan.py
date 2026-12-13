# feature:phased-plans
"""plan.py on phased and one-piece plans: check, status, brief and record. No network, no Claude.
Run: uv run pytest skills/phased-plan/tests"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
PLAN_PY = SKILL / "plan.py"
EXAMPLE = SKILL / "example-PLAN.md"


def run(cwd, *args):
    """plan.py run from a project folder, as the agents run it."""
    p = subprocess.run([sys.executable, "-I", str(PLAN_PY), *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


@pytest.fixture
def proj(tmp_path):
    """A project folder holding the example plan as plans/PLAN.md, with the research file it names."""
    (tmp_path / "plans" / "research").mkdir(parents=True)
    shutil.copy(EXAMPLE, tmp_path / "plans" / "PLAN.md")
    (tmp_path / "plans" / "research" / "phase-3-amounts.md").write_text("## Parsing amounts\nA number, a unit, a name.\n",
                                                                         encoding="utf-8")
    return tmp_path


def edit(proj, old, new, count=1):
    p = proj / "plans" / "PLAN.md"
    text = p.read_text(encoding="utf-8")
    assert old in text, f"the example no longer holds: {old!r}"
    p.write_text(text.replace(old, new, count), encoding="utf-8")


def fails(out):
    return [l for l in out.splitlines() if l.startswith("FAIL ")]


# ---- check -------------------------------------------------------------------------------------------------

def test_the_example_plan_passes_the_check(proj):
    rc, out = run(proj, "check")
    assert rc == 0, out
    assert fails(out) == []
    assert re.search(r"^plan check: PASS \(3 phases, 7 requirements, largest brief \d+ words\)$", out, re.M), out


CASES = [
    # (what the planner got wrong, edit (old, new), the rule the FAIL line names)
    ("a requirement no phase builds", ("- Requirements: 4-5", "- Requirements: 4"), "FAIL requirements: R5 is in no phase"),
    ("a requirement in two phases", ("- Requirements: 6-7", "- Requirements: 5-7"), "FAIL requirements: R5 is in phases 2 and 3"),
    ("a phase naming a requirement that does not exist", ("- Requirements: 6-7", "- Requirements: 6-8"),
     "FAIL requirements: phase 3 names R8, which is not under ## Requirements"),
    ("a done-check no phase serves", ("- Serves: done-check 1, 2, 3", "- Serves: done-check 1, 2"),
     "FAIL serves: done-check 3 is served by no phase"),
    ("a phase serving a done-check that does not exist", ("- Serves: done-check 2", "- Serves: done-check 2, 4"),
     "FAIL serves: phase 2 names done-check 4, which is not under ## Done when"),
    ("a phase with no checkpoint", ("- Checkpoint: `bun test week` passes, including a box of exactly five recipes.\n", ""),
     "FAIL phase 2: no Checkpoint line"),
    ("a phase with no Ends with", ("- Ends with: a pasted link shows up in the box as a saved recipe, and is still there after a restart.\n", ""),
     "FAIL phase 1: no Ends with line"),
    ("phases out of order", ("### Phase 2: Plan the week", "### Phase 4: Plan the week"),
     "FAIL phases: numbered 1, 4, 3; they must run 1, 2, 3"),
    ("a research file that is not there", ("phase-3-amounts.md \"## Parsing", "phase-3-units.md \"## Parsing"),
     "FAIL research: phase 3 names plans/research/phase-3-units.md, which does not exist"),
    ("a research heading that is not in its file", ("phase-3-amounts.md \"## Parsing amounts\"", "phase-3-amounts.md \"## Units\""),
     "FAIL research: phase 3 names heading \"## Units\", which plans/research/phase-3-amounts.md does not have"),
    ("research that waits on a later phase", ("- Research: plans/research/phase-3-amounts.md \"## Parsing amounts\"",
                                              "- Research: after phase 3: which units appear in saved recipes"),
     "FAIL research: phase 3 waits on phase 3; research can only wait on an earlier phase"),
    ("a stop-for-a-look line that is not yes or no", ("- Stop for a look: yes", "- Stop for a look: maybe"),
     "FAIL phase 1: Stop for a look is \"maybe\"; write yes or no"),
    ("a look stop on the last phase", ("amounts.md \"## Parsing amounts\"\n", "amounts.md \"## Parsing amounts\"\n- Stop for a look: yes\n"),
     "FAIL phase 3: the last phase is looked at by the final evaluation; drop its Stop for a look"),
    ("an acceptance line naming a requirement that does not exist", ("Done 2 / R4–R5 (user)", "Done 2 / R4–R9 (user)"),
     "FAIL acceptance: a criterion names R9, which is not under ## Requirements"),
    ("an acceptance line naming a done-check that does not exist", ("- [ ] Done 3 / R6–R7", "- [ ] Done 6 / R6–R7"),
     "FAIL acceptance: a criterion names done-check 6, which is not under ## Done when"),
    ("two requirements with one number", ("5. (default) \"Swap\"", "4. (default) \"Swap\""), "FAIL requirements: R4 is numbered twice"),
    ("a missing Done when", ("## Done when", "## Finished when"), "FAIL sections: no ## Done when"),
    ("six done-checks", ("3. The user opens \"Shopping list\"",
                         "4. a\n5. b\n6. c\n3. The user opens \"Shopping list\""),
     "FAIL done when: 6 checks; write 3 to 5"),
]


@pytest.mark.parametrize("why,change,line", CASES, ids=[c[0] for c in CASES])
def test_a_broken_phased_plan_fails_with_a_line_naming_what_is_wrong(proj, why, change, line):
    edit(proj, *change)
    rc, out = run(proj, "check")
    assert rc == 1, out
    assert line in fails(out), out
    assert re.search(r"^plan check: FAIL \d+$", out, re.M), out


def test_a_requirement_over_40_words_fails(proj):
    long = " ".join(["word"] * 41)
    edit(proj, "5. (default) \"Swap\" on a day replaces that dinner with another recipe not already in the week.", "5. " + long)
    rc, out = run(proj, "check")
    assert rc == 1
    assert "FAIL requirements: R5 is 41 words; at most 40" in fails(out), out


def test_a_phase_whose_brief_is_over_900_words_fails_and_names_the_phase(proj):
    edit(proj, "- Ends with: \"This week\" shows five different dinners and Swap replaces one.",
         "- Ends with: \"This week\" shows five different dinners and Swap replaces one. " + " ".join(["more"] * 900))
    rc, out = run(proj, "check")
    assert rc == 1
    assert any(re.match(r"FAIL brief: phase 2 is \d+ words without the Ask; at most 900", l) for l in fails(out)), out


def test_research_that_waits_on_an_earlier_phase_passes(proj):
    edit(proj, "- Research: plans/research/phase-3-amounts.md \"## Parsing amounts\"",
         "- Research: after phase 1: which units appear in the saved recipes")
    rc, out = run(proj, "check")
    assert rc == 0, out


def test_one_piece_plan_is_checked_against_the_900_word_cap(proj):
    text = (proj / "plans" / "PLAN.md").read_text(encoding="utf-8")
    one = re.sub(r"## Phases\n.*?(?=\n## Constraints)", "", text, flags=re.S)
    (proj / "plans" / "PLAN.md").write_text(one, encoding="utf-8")
    rc, out = run(proj, "check")
    assert rc == 0, out
    assert re.search(r"^plan check: PASS \(one piece, 7 requirements, \d+ words without the Ask\)$", out, re.M), out
    (proj / "plans" / "PLAN.md").write_text(one.replace("## Constraints\n", "## Constraints\n" + "w " * 900), encoding="utf-8")
    rc, out = run(proj, "check")
    assert rc == 1
    assert any(re.match(r"FAIL words: \d+ words without the Ask; at most 900", l) for l in fails(out)), out


def test_a_missing_plan_is_a_usage_error(tmp_path):
    rc, out = run(tmp_path, "check")
    assert rc == 2
    assert "no plan at plans/PLAN.md" in out


# ---- status and record -------------------------------------------------------------------------------------

def test_status_before_any_work_starts_at_phase_1(proj):
    rc, out = run(proj, "status")
    assert rc == 0, out
    assert out.splitlines() == [
        "phase 1 Keep recipes: not started (stop for a look)",
        "phase 2 Plan the week: not started",
        "phase 3 Shopping list: not started",
        "next: phase 1",
    ]


def stamp(proj, n):
    """The time plan.py status shows for phase n's last checkpoint, as the evaluator copies it into EVAL.md."""
    rc, out = run(proj, "status")
    m = re.search(rf"^phase {n} .*?: (?:passed|failed) (\d{{4}}-\d\d-\d\d \d\d:\d\d ET)", out, re.M)
    assert m, out
    return m.group(1)


def look(proj, n, verdict, when=None):
    """EVAL.md as the evaluator writes it after a phase look."""
    when = when or stamp(proj, n)
    (proj / "plans" / "EVAL.md").write_text(
        f"# Eval — 2026-12-13 — recipe box\nVerdict: {verdict}\nPhase: {n}, checkpoint passed {when}\n\n## Fix next\n",
        encoding="utf-8")


def next_line(proj):
    rc, out = run(proj, "status")
    assert rc == 0, out
    return out.splitlines()[-1]


def test_record_appends_a_checkpoint_and_status_moves_on(proj):
    rc, out = run(proj, "record", "2", "failed", "x")  # a failed record needs no earlier pass
    assert rc == 0, out
    (proj / "plans" / "WORKER_NOTES.md").unlink()
    rc, out = run(proj, "record", "1", "passed", "bun test import: 3 pass; restart kept 3 recipes")
    assert rc == 0, out
    assert re.match(r"^recorded: ## Phase 1 checkpoint: passed — \d{4}-\d\d-\d\d \d\d:\d\d ET$", out.strip()), out
    notes = (proj / "plans" / "WORKER_NOTES.md").read_text(encoding="utf-8")
    assert re.search(r"^## Phase 1 checkpoint: passed — .* ET\nbun test import: 3 pass; restart kept 3 recipes\n", notes, re.M)
    rc, out = run(proj, "status")
    assert out.splitlines()[0].startswith("phase 1 Keep recipes: passed ")
    look(proj, 1, "continue")
    assert next_line(proj) == "next: phase 2"


def test_record_keeps_what_the_notes_already_hold(proj):
    notes = proj / "plans" / "WORKER_NOTES.md"
    notes.write_text("# Worker notes\n- launch: bun dev", encoding="utf-8")
    run(proj, "record", "1", "passed", "ok")
    text = notes.read_text(encoding="utf-8")
    assert text.startswith("# Worker notes\n- launch: bun dev\n\n## Phase 1 checkpoint: passed")


def test_a_phase_cannot_pass_before_the_phase_before_it(proj):
    rc, out = run(proj, "record", "2", "passed", "bun test week: 4 pass")
    assert rc == 1
    assert "not recorded: phase 1 has not passed its checkpoint" in out
    assert not (proj / "plans" / "WORKER_NOTES.md").exists()


def test_a_failed_checkpoint_keeps_the_phase_current_and_the_latest_record_wins(proj):
    run(proj, "record", "1", "failed", "restart lost the recipes")
    rc, out = run(proj, "status")
    assert out.splitlines()[0].startswith("phase 1 Keep recipes: failed ")
    assert out.splitlines()[-1] == "next: phase 1"
    run(proj, "record", "1", "passed", "restart kept them")
    assert next_line(proj) == 'next: evaluator "phase 1"'


def test_record_needs_evidence_and_a_known_phase(proj):
    rc, out = run(proj, "record", "1", "passed")
    assert rc == 2
    rc, out = run(proj, "record", "9", "passed", "x")
    assert rc == 2
    assert "no phase 9 in plans/PLAN.md" in out
    rc, out = run(proj, "record", "1", "done", "x")
    assert rc == 2


def test_a_look_phase_goes_to_the_evaluator_and_its_verdict_decides_what_follows(proj):
    run(proj, "record", "1", "passed", "ok")
    assert next_line(proj) == 'next: evaluator "phase 1"'
    look(proj, 1, "continue", when="2000-01-01 00:00 ET")  # a look at an earlier checkpoint of the phase
    assert next_line(proj) == 'next: evaluator "phase 1"'
    look(proj, 1, "rerun worker")
    assert next_line(proj) == "next: phase 1: fix what plans/EVAL.md lists, then record its checkpoint again"
    look(proj, 1, "replan")
    assert next_line(proj) == 'next: planner "Replan based on plans/EVAL.md"'
    look(proj, 1, "continue")
    assert next_line(proj) == "next: phase 2"


def test_all_phases_passed_hands_over_to_the_evaluator(proj):
    for n in ("1", "2", "3"):
        run(proj, "record", n, "passed", "ok")
    assert next_line(proj) == 'next: evaluator "."'


def test_a_phase_whose_research_waits_sends_the_next_step_to_the_planner(proj):
    edit(proj, "- Research: plans/research/phase-3-amounts.md \"## Parsing amounts\"",
         "- Research: after phase 2: which units appear in the saved recipes")
    run(proj, "record", "1", "passed", "ok")
    look(proj, 1, "continue")
    rc, out = run(proj, "status")
    assert "phase 3 Shopping list: not started (research waits on phase 2)" in out.splitlines()
    assert out.splitlines()[-1] == "next: phase 2"
    run(proj, "record", "2", "passed", "ok")
    assert next_line(proj) == 'next: planner "phase 3"'


def test_status_on_a_one_piece_plan_says_so(proj):
    text = (proj / "plans" / "PLAN.md").read_text(encoding="utf-8")
    (proj / "plans" / "PLAN.md").write_text(re.sub(r"## Phases\n.*?(?=\n## Constraints)", "", text, flags=re.S),
                                            encoding="utf-8")
    rc, out = run(proj, "status")
    assert rc == 0
    assert out.strip() == "one piece: plans/PLAN.md has no ## Phases"


# ---- brief -------------------------------------------------------------------------------------------------

def test_every_phase_brief_carries_the_ask_and_the_done_checks(proj):
    plan = (proj / "plans" / "PLAN.md").read_text(encoding="utf-8")
    ask = re.search(r"## Ask\n(.*?)\n## ", plan, re.S).group(1).strip()
    done = re.search(r"## Done when\n(.*?)\n## ", plan, re.S).group(1).strip()
    for n in ("1", "2", "3"):
        rc, out = run(proj, "brief", n)
        assert rc == 0, out
        assert ask in out
        assert done in out
        assert "## What to build" in out and "## Constraints" in out


def test_a_brief_holds_its_own_requirements_and_criteria_and_no_other_phases(proj):
    rc, out = run(proj, "brief", "2")
    assert out.splitlines()[0] == "# Phase 2 of 3: Plan the week (from plans/PLAN.md)"
    assert "4. (user, \"Five dinners, no recipe twice in a week\")" in out
    assert "5. (default) \"Swap\"" in out
    assert "B. Planning the week: serves done-check 2" in out
    assert "1. (user, \"Any recipe page" not in out
    assert "6. (user," not in out
    assert "- [ ] Done 2 / R4–R5 (user)" in out
    assert "- [ ] Done 1 / R1:" not in out
    assert "- Checkpoint: `bun test week`" in out
    assert "phase 1 Keep recipes: not started (stop for a look) — ends with: a pasted link shows up" in out
    assert "phase 3 Shopping list: not started — ends with: the shopping list" in out


def test_a_brief_carries_the_amendments(proj):
    with open(proj / "plans" / "PLAN.md", "a", encoding="utf-8") as f:
        f.write("\n## Amendments\n- 2026-12-13 \"make the Swap button green\"\n  - [ ] Swap is green. (user)\n")
    rc, out = run(proj, "brief", "1")
    assert "## Amendments" in out and "make the Swap button green" in out


def test_a_brief_for_a_missing_phase_is_a_usage_error(proj):
    rc, out = run(proj, "brief", "4")
    assert rc == 2
    assert "no phase 4 in plans/PLAN.md" in out


def test_plan_and_notes_can_be_named(proj, tmp_path_factory):
    other = tmp_path_factory.mktemp("elsewhere")
    rc, out = run(other, "status", "--plan", str(proj / "plans" / "PLAN.md"), "--notes", str(other / "N.md"))
    assert rc == 0, out
    assert out.splitlines()[-1] == "next: phase 1"
