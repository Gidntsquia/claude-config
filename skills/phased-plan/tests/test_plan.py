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
    assert re.search(r"^plan check: PASS \(3 phases, 7 requirements, largest brief \d+ words without the Ask\)$", out, re.M), out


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
    ("a phase heading in another form", ("### Phase 2: Plan the week", "### Phase 2 — Plan the week"),
     "FAIL phases: \"### Phase 2 — Plan the week\" is not a phase heading; write `### Phase <n>: <name>`"),
    ("requirements as words", ("- Requirements: 4-5", "- Requirements: 4 to 5"),
     "FAIL phase 2: Requirements is \"4 to 5\"; write numbers and ranges, like 1-4, 7"),
    ("serves as a group letter", ("- Serves: done-check 2", "- Serves: B"),
     "FAIL phase 2: Serves is \"B\"; write numbers and ranges, like done-check 1, 2"),
    ("a phase missing a done-check its group serves", ("- Serves: done-check 2", "- Serves: done-check 1"),
     "FAIL serves: phase 2 builds requirements from group B, which serves done-check 2; add it to the phase's Serves line, "
     "or correct the group's serves line"),
    ("an also line no phase builds", ("5. (default) \"Swap\"", "also, built after the above: printing; sharing.\n5. (default) \"Swap\""),
     "FAIL requirements: \"also, built after the above: printing; sharing.\" has no requirement number, so no phase "
     "builds it; number its items into the phase they belong to"),
    ("a requirement's second line not indented", ("5. (default) \"Swap\" on a day", "5. (default) \"Swap\"\non a day"),
     "FAIL requirements: \"on a day replaces that dinner with another recipe not alread\" is not a requirement, "
     "group or wrapped line; indent a requirement's second line, or number it"),
    ("a group with no done-check", ("B. Planning the week: serves done-check 2", "B. Planning the week"),
     "FAIL requirements: group \"B. Planning the week\" names no done-check; end it with serves done-check <n>"),
    ("a criterion naming no requirement", ("- [ ] Done 1 / R2–R3:", "- [ ] Lists:"),
     "FAIL acceptance: \"- [ ] Lists: the box lists the saved recipes newest first, a\" names no R<n> or Done <n>, "
     "so no phase's brief shows it"),
    ("a second research heading the file lacks",
     ("- Research: plans/research/phase-3-amounts.md \"## Parsing amounts\"",
      "- Research: plans/research/phase-3-amounts.md \"## Parsing amounts\", \"## Units\""),
     "FAIL research: phase 3 names heading \"## Units\", which plans/research/phase-3-amounts.md does not have"),
    ("research naming a file and a wait", ("- Research: plans/research/phase-3-amounts.md \"## Parsing amounts\"",
                                           "- Research: after phase 1: units; plans/research/phase-3-amounts.md"),
     "FAIL research: phase 3 names a file and \"after phase\"; write one: the file, or what waits"),
    ("a research heading without quotes", ("phase-3-amounts.md \"## Parsing amounts\"", "phase-3-amounts.md ## Parsing amounts"),
     "FAIL research: phase 3: put the heading in quotes, like plans/research/phase-3-amounts.md \"## <heading>\""),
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
    assert "FAIL requirements: R5 is 41 words without its tag; at most 40" in fails(out), out


def test_a_requirement_s_tag_is_not_counted(proj):
    edit(proj, "5. (default) \"Swap\" on a day replaces that dinner with another recipe not already in the week.",
         "5. (user, \"a long label of the option the user picked in round two\") " + " ".join(["word"] * 40))
    rc, out = run(proj, "check")
    assert rc == 0, out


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

LOG = Path("plans") / "CHECKPOINTS.md"


def test_status_before_any_work_starts_at_phase_1(proj):
    rc, out = run(proj, "status")
    assert rc == 0, out
    assert out.splitlines() == [
        "phase 1 Keep recipes: to build (stop for a look)",
        "phase 2 Plan the week: to build",
        "phase 3 Shopping list: to build",
        "next: phase 1",
    ]


def stamp(proj, n):
    """The date and time plan.py status shows for phase n's last checkpoint, as the evaluator copies it."""
    rc, out = run(proj, "status")
    m = re.search(rf"^phase {n} .*?: (?:passed|failed) (\d{{4}}-\d\d-\d\d \d\d:\d\d) ET", out, re.M)
    assert m, out
    return m.group(1)


def look(proj, n, verdict, when=None, phase_line="Phase: {n}, checkpoint passed {when} ET"):
    """EVAL.md as the evaluator writes it after a phase look."""
    when = when or stamp(proj, n)
    (proj / "plans" / "EVAL.md").write_text(
        f"# Eval — 2026-12-13 — recipe box\nVerdict: {verdict}\n{phase_line.format(n=n, when=when)}\n\n## Fix next\n",
        encoding="utf-8")


def final(proj, verdict):
    """EVAL.md as the evaluator writes it after the final evaluation: no Phase line."""
    (proj / "plans" / "EVAL.md").write_text(f"# Eval — 2026-12-13 — recipe box\nVerdict: {verdict}\n", encoding="utf-8")


def next_line(proj):
    rc, out = run(proj, "status")
    assert rc == 0, out
    return out.splitlines()[-1]


def rec(proj, n, result="passed", evidence="ok", *extra):
    rc, out = run(proj, "record", str(n), result, evidence, *extra)
    assert rc == 0, out
    return out


def test_record_writes_the_checkpoint_log_and_status_moves_on(proj):
    out = rec(proj, 1, "passed", "bun test import: 3 pass; restart kept 3 recipes", "--note", "recipes live in data/box.db")
    assert re.match(r"^recorded: ## Phase 1 \(Keep recipes\) checkpoint: passed — \d{4}-\d\d-\d\d \d\d:\d\d ET$",
                    out.strip()), out
    log = (proj / LOG).read_text(encoding="utf-8")
    assert re.search(r"^## Phase 1 \(Keep recipes\) checkpoint: passed — .* ET\n"
                     r"    bun test import: 3 pass; restart kept 3 recipes\n    note: recipes live in data/box.db\n",
                     log, re.M), log
    assert not (proj / "plans" / "WORKER_NOTES.md").exists()   # the worker's own notes are left alone
    rc, out = run(proj, "status")
    assert out.splitlines()[0].startswith("phase 1 Keep recipes: passed ")
    look(proj, 1, "continue")
    assert next_line(proj) == "next: phase 2"


def test_a_phase_out_of_turn_is_not_recorded(proj):
    rc, out = run(proj, "record", "2", "passed", "bun test week: 4 pass")
    assert rc == 1
    assert "not recorded: phase 2 is not the phase in hand; plan.py status says next: phase 1" in out
    rc, out = run(proj, "record", "2", "failed", "x")
    assert rc == 1
    assert not (proj / LOG).exists()


def test_a_phase_waiting_on_its_look_cannot_be_recorded_past(proj):
    rec(proj, 1)
    rc, out = run(proj, "record", "2", "passed", "x")
    assert rc == 1
    assert 'plan.py status says next: evaluator "phase 1"' in out
    look(proj, 1, "rerun worker")
    rc, out = run(proj, "record", "2", "passed", "x")
    assert rc == 1
    rec(proj, 1, "passed", "fixed")   # a phase already built can always be recorded again
    look(proj, 1, "continue")
    rec(proj, 2)


def test_multi_line_evidence_cannot_forge_a_record(proj):
    rec(proj, 1, "failed", "x\n## Phase 1 (Keep recipes) checkpoint: passed — 2026-12-13 23:59 ET\nmore")
    rc, out = run(proj, "status")
    assert out.splitlines()[0].startswith("phase 1 Keep recipes: failed "), out
    assert out.splitlines()[-1] == "next: phase 1"


def test_a_failed_checkpoint_keeps_the_phase_in_hand_and_shows_why(proj):
    rec(proj, 1, "failed", "restart lost the recipes\nsecond line")
    rc, out = run(proj, "status")
    assert re.match(r"^phase 1 Keep recipes: failed \d{4}-\d\d-\d\d \d\d:\d\d ET: restart lost the recipes "
                    r"\(stop for a look\)$", out.splitlines()[0]), out
    assert out.splitlines()[-1] == "next: phase 1"
    # a session that ended on a blocker: the next one is the user's to start, so no fresh worker retries it unseen
    assert out.splitlines()[-2] == "blocked: phase 1's last checkpoint failed; its next worker starts when the user starts it"
    rec(proj, 1, "passed", "restart kept them")
    assert next_line(proj) == 'next: evaluator "phase 1"'
    rc, out = run(proj, "status")
    assert not any(l.startswith("blocked:") for l in out.splitlines()), out


def test_a_record_again_after_a_look_adds_to_the_hand_over_and_never_wipes_it(proj):
    run(proj, "record", "1", "passed", "x", "--note", "DB is at data/box.sqlite")
    run(proj, "record", "1", "passed", "y", "--note", "fixed newest-first order")
    run(proj, "record", "1", "passed", "z")
    rc, out = run(proj, "brief", "2")
    line = next(l for l in out.splitlines() if l.startswith("- phase 1 "))
    assert line.endswith(": DB is at data/box.sqlite; then: fixed newest-first order"), line


def test_status_prints_none_of_the_words_the_worker_may_not_end_on(proj):
    """a worker pastes status lines into its hand-off; worker.md calls a message with these words not final"""
    worker_md = (Path(__file__).resolve().parents[3] / "agents" / "worker.md").read_text(encoding="utf-8")
    banned = re.findall(r'"([^"]+)"', re.search(r'Any other message\s*\((.*?)\) is not a final message',
                                                worker_md, re.S).group(1))
    rec(proj, 1, "failed", "x")
    rc, out = run(proj, "status")
    for b in banned:
        assert b not in out, b


def test_record_needs_evidence_and_a_known_phase(proj):
    rc, out = run(proj, "record", "1", "passed")
    assert rc == 2
    rc, out = run(proj, "record", "9", "passed", "x")
    assert rc == 2
    assert "no phase 9 in plans/PLAN.md" in out
    rc, out = run(proj, "record", "1", "done", "x")
    assert rc == 2


def test_a_look_phase_goes_to_the_evaluator_and_its_verdict_decides_what_follows(proj):
    rec(proj, 1)
    assert next_line(proj) == 'next: evaluator "phase 1"'
    look(proj, 1, "continue", when="2000-01-01 00:00")  # a look at a checkpoint the phase never recorded
    assert next_line(proj) == 'next: evaluator "phase 1"'
    look(proj, 1, "rerun worker")
    assert next_line(proj) == "next: phase 1: fix what plans/EVAL.md lists, then record its checkpoint again"
    look(proj, 1, "replan")
    assert next_line(proj) == 'next: planner "Replan based on plans/EVAL.md"'
    look(proj, 1, "continue")
    assert next_line(proj) == "next: phase 2"
    look(proj, 1, "ship")    # the final-evaluation word on a phase look reads as continue
    assert next_line(proj) == "next: phase 2"


@pytest.mark.parametrize("phase_line", [
    "Phase: {n}, checkpoint passed {when} ET",
    "Phase: {n}, checkpoint passed {when} ET ET",
    "Phase: {n}, checkpoint passed {when}",
    "**Phase:** {n}, checkpoint passed {when} ET.",
    "- Phase: {n} — checkpoint passed {when} ET",
])
def test_the_look_is_found_however_the_evaluator_wrote_the_time(proj, phase_line):
    print("case:", phase_line)
    rec(proj, 1)
    look(proj, 1, "continue", phase_line=phase_line)
    assert next_line(proj) == "next: phase 2"


def test_a_bold_verdict_is_read(proj):
    rec(proj, 1)
    (proj / "plans" / "EVAL.md").write_text(f"**Verdict:** continue\nPhase: 1, checkpoint passed {stamp(proj, 1)} ET\n",
                                           encoding="utf-8")
    assert next_line(proj) == "next: phase 2"


def test_a_fix_recorded_after_the_look_asks_for_a_new_look_even_in_the_same_minute(proj):
    rec(proj, 1)
    look(proj, 1, "rerun worker")
    assert next_line(proj).startswith("next: phase 1: fix")
    rec(proj, 1, "passed", "fixed")  # very likely the same minute as the first record
    assert next_line(proj) == 'next: evaluator "phase 1"'


def test_a_fix_that_ends_on_a_blocker_keeps_the_look_s_list_as_the_work(proj):
    rec(proj, 1)
    look(proj, 1, "rerun worker")
    rec(proj, 1, "failed", "bun test import: cannot reach the recipe site")
    rc, out = run(proj, "status")
    assert out.splitlines()[-2].startswith("blocked: phase 1's last checkpoint failed")
    assert out.splitlines()[-1] == "next: phase 1: fix what plans/EVAL.md lists, then record its checkpoint again"
    rec(proj, 1, "passed", "fixed")
    assert next_line(proj) == 'next: evaluator "phase 1"'


def test_a_look_on_the_phone_is_looked_at_again_on_the_phone(proj):
    rec(proj, 1)
    look(proj, 1, "rerun worker", phase_line="phone path\nPhase: {n}, checkpoint passed {when} ET")
    assert next_line(proj).startswith("next: phase 1: fix")
    rec(proj, 1, "passed", "fixed")
    assert next_line(proj) == 'next: evaluator "phase 1 phone"'


def test_a_final_style_replan_written_mid_build_goes_to_the_planner(proj):
    """an EVAL.md with no Phase line and a replan verdict, as the evaluator writes it when the user asks for a change
    outside a look: building the old next phase would build what the user wants changed"""
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    final(proj, "replan")
    assert next_line(proj) == 'next: planner "Replan based on plans/EVAL.md"'
    final(proj, "rerun worker")   # any other no-Phase verdict mid-build is the last run's, and changes nothing
    assert next_line(proj) == "next: phase 3"


def test_a_phase_recorded_again_after_its_look_said_continue_needs_no_new_look(proj):
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    rec(proj, 1, "passed", "rerun while building phase 3: still passes")
    assert next_line(proj) == "next: phase 3"


def test_all_phases_passed_hands_over_to_the_evaluator_and_its_verdict(proj):
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    rec(proj, 3)
    assert next_line(proj) == 'next: evaluator "."'
    final(proj, "rerun worker")
    fix = "next: fix: what plans/EVAL.md lists, then record the phase each fix belongs to"
    assert next_line(proj) == fix
    rec(proj, 3, "failed", "the fix broke the list")
    assert next_line(proj) == fix                        # still the evaluation's list, not a phase's
    rec(proj, 3, "passed", "fixed milk")                 # a fix recorded after the evaluation: look again
    assert next_line(proj) == 'next: evaluator "."'
    (proj / "plans" / "EVAL.md").write_text("# Eval — 2026-12-14 — recipe box\nVerdict: rerun worker\n", encoding="utf-8")
    # a new evaluation after that record (another day's): its list is the work
    assert next_line(proj) == fix
    final(proj, "replan")
    assert next_line(proj) == 'next: planner "Replan based on plans/EVAL.md"'
    final(proj, "ship")
    assert next_line(proj) == "next: done: plans/EVAL.md says ship"


def test_a_phase_whose_research_waits_sends_the_next_step_to_the_planner(proj):
    edit(proj, "- Research: plans/research/phase-3-amounts.md \"## Parsing amounts\"",
         "- Research: after phase 2: which units appear in the saved recipes")
    rec(proj, 1)
    look(proj, 1, "continue")
    rc, out = run(proj, "status")
    assert "phase 3 Shopping list: to build (research waits on phase 2)" in out.splitlines()
    assert out.splitlines()[-1] == "next: phase 2"
    rec(proj, 2)
    assert next_line(proj) == 'next: planner "phase 3"'
    rc, out = run(proj, "record", "3", "passed", "x")
    assert rc == 1


def test_after_a_replan_an_old_phase_records_do_not_count_for_a_renamed_phase(proj):
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2, "failed", "week view crashed")
    # the replan swaps the two unbuilt phases: phase 2 is now the shopping list
    edit(proj, "### Phase 2: Plan the week", "### Phase 2: Shopping list first")
    rc, out = run(proj, "status")
    assert "phase 2 Shopping list first: to build" in out.splitlines(), out


def test_status_and_record_refuse_a_plan_that_fails_its_check(proj):
    edit(proj, "### Phase 2: Plan the week", "### Phase 4: Plan the week")
    rc, out = run(proj, "status")
    assert rc == 1
    assert "FAIL phases: numbered 1, 4, 3; they must run 1, 2, 3" in out
    assert out.splitlines()[-1] == 'next: planner "Fix plans/PLAN.md so plan.py check passes"'
    rc, out = run(proj, "record", "1", "passed", "x")
    assert rc == 1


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


def test_a_brief_carries_the_earlier_phases_checkpoints(proj):
    """the last phase reruns them, and any phase's checkpoint may start from an earlier one's (its import, its data)"""
    rc, out = run(proj, "brief", "3")
    assert "phase 2 Plan the week: to build — ends with: \"This week\" shows five different dinners and Swap replaces " \
           "one. — checkpoint: `bun test week` passes, including a box of exactly five recipes." in out
    rc, out = run(proj, "brief", "2")
    assert "phase 1 Keep recipes" in out and "— checkpoint: `bun test" in out.split("## Other phases")[1].splitlines()[1]
    assert "checkpoint: `bun test week`" not in out.split("## Other phases")[1]   # its own is in its block
    rc, out = run(proj, "brief", "1")
    assert "— checkpoint:" not in out.split("## Other phases")[1]   # later phases' checkpoints are not its work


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
    assert "phase 1 Keep recipes: to build (stop for a look) — ends with: a pasted link shows up" in out
    assert "phase 3 Shopping list: to build — ends with: the shopping list" in out


def test_a_brief_carries_the_amendments_for_its_phase_only(proj):
    with open(proj / "plans" / "PLAN.md", "a", encoding="utf-8") as f:
        f.write("\n## Amendments\n"
                "- 2026-12-13 \"make the Swap button green\"\n  - [ ] R5: Swap is green. (user)\n"
                "- 2026-12-13 \"show the source link\"\n  - [ ] R1: each recipe links its page.\n    Replaces: R1\n"
                "- 2026-12-13 \"bigger text\"\n  - [ ] text is at least 16px everywhere. (user)\n")
    rc, out = run(proj, "brief", "2")
    assert "## Amendments for this phase" in out
    assert "make the Swap button green" in out and "bigger text" in out
    assert "show the source link" not in out
    rc, out = run(proj, "brief", "1")
    assert "show the source link" in out and "Replaces: R1" in out and "bigger text" in out
    assert "make the Swap button green" not in out


def test_a_brief_for_a_missing_phase_is_a_usage_error(proj):
    rc, out = run(proj, "brief", "4")
    assert rc == 2
    assert "no phase 4 in plans/PLAN.md" in out


def test_plan_and_log_can_be_named(proj, tmp_path_factory):
    other = tmp_path_factory.mktemp("elsewhere")
    plan = str(proj / "plans" / "PLAN.md")
    rc, out = run(other, "record", "1", "passed", "ok", "--plan", plan, "--log", str(other / "L.md"))
    assert rc == 0, out
    assert (other / "L.md").is_file() and not (proj / LOG).exists()
    rc, out = run(other, "status", "--plan", plan, "--log", str(other / "L.md"))
    assert out.splitlines()[-1] == 'next: evaluator "phase 1"'


def test_with_a_look_after_each_phase_a_blocker_on_phase_2_never_reopens_phase_1_s_look(proj):
    edit(proj, "- Checkpoint: `bun test week`", "- Stop for a look: yes\n- Checkpoint: `bun test week`")
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    look(proj, 2, "rerun worker")
    rec(proj, 2, "failed", "bun test week: boom")
    rc, out = run(proj, "status")
    assert out.splitlines()[-2].startswith("blocked: phase 2's")
    assert out.splitlines()[-1] == "next: phase 2: fix what plans/EVAL.md lists, then record its checkpoint again"


def test_a_look_at_the_newer_of_two_records_in_one_minute_is_not_read_as_fixed(proj):
    rec(proj, 1, "passed", "first")
    rec(proj, 1, "passed", "rerun after a tweak")   # very likely the same minute
    look(proj, 1, "rerun worker")
    assert next_line(proj).startswith("next: phase 1: fix")


def test_the_final_fix_round_does_not_go_by_file_times(proj):
    """a clone, a copy or a checkout rewrites file times; the record carries which evaluation it came after"""
    import os
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    rec(proj, 3)
    final(proj, "rerun worker")
    log, ev = proj / "plans" / "CHECKPOINTS.md", proj / "plans" / "EVAL.md"
    os.utime(log, (ev.stat().st_mtime + 60,) * 2)    # the log looks newer, but no fix was recorded
    assert next_line(proj).startswith("next: fix:")
    rec(proj, 2, "passed", "fixed swap")
    os.utime(ev, (log.stat().st_mtime + 60,) * 2)    # the evaluation looks newer, but the fix answered it
    assert next_line(proj) == 'next: evaluator "."'
    assert "    answers evaluation: " in log.read_text(encoding="utf-8")


def test_a_phase_built_after_a_continue_names_no_evaluation(proj):
    """the next phase's record answers nothing: only a fix of a rerun (or a rebuild after a replan) names the look"""
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    log = (proj / "plans" / "CHECKPOINTS.md").read_text(encoding="utf-8")
    assert "answers evaluation" not in log.split("## Phase 2")[-1]
    assert next_line(proj).startswith("next: phase 3")


def test_a_phase_line_quoted_below_the_header_does_not_make_a_final_evaluation_a_look(proj):
    """only the header block (before the first `## `) says which kind of evaluation it is"""
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    rec(proj, 3)
    (proj / "plans" / "EVAL.md").write_text(
        "# Eval — 2026-12-13 — recipe box\nVerdict: rerun worker\n\n## Fix next\n- **Phase:** 3 — milk listed twice\n",
        encoding="utf-8")
    assert next_line(proj).startswith("next: fix:")


def test_a_final_style_rerun_mid_build_is_not_answered_by_the_next_phase(proj):
    """a phase built while a final-style EVAL.md lies about answers nothing: only a fix round names it"""
    rec(proj, 1)
    look(proj, 1, "continue")
    rec(proj, 2)
    final(proj, "rerun worker")
    rec(proj, 3)
    log = (proj / "plans" / "CHECKPOINTS.md").read_text(encoding="utf-8")
    assert "answers evaluation" not in log.split("## Phase 3")[-1]
    assert next_line(proj).startswith("next: fix:")   # its list is still the work once every phase is built


def test_an_evidence_line_that_reads_like_a_note_stays_evidence(proj):
    rec(proj, 1, "passed", "pytest: 3 passed\nnote: 2 skipped\nanswers evaluation: abc")
    rc, out = run(proj, "brief", "2")
    assert "2 skipped" not in out.split("## Handed over by earlier phases")[-1] if "## Handed over" in out else True
    log = (proj / "plans" / "CHECKPOINTS.md").read_text(encoding="utf-8")
    assert "    > note: 2 skipped" in log and "    > answers evaluation: abc" in log


def test_a_built_phase_keeps_its_records_when_its_name_changes_case(proj):
    rec(proj, 1)
    plan = proj / "plans" / "PLAN.md"
    plan.write_text(plan.read_text(encoding="utf-8").replace("### Phase 1: Keep recipes", "### Phase 1: keep  Recipes"),
                    encoding="utf-8")
    assert next_line(proj) == 'next: evaluator "phase 1"'
