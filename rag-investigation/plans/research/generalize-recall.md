# Generalizing the planner's recall of earlier research

Answers: where planner.md line 25 came from, which lines of the patch pin one file or one situation, what a general recall rule can look like, which checks break when line 25 goes.

Researched 2026-12-11, 7:53 PM ET, by one researcher (tier repo, one open question). No pick was run and no `claude` started.

## Where line 25 came from

- Line 25 of `patches/files/agents/planner.md` ("When a plan includes an agent definition … read `docs/agent-style.md` …") was not added by the patch. It is line 19 of claude-config's `agents/planner.md` at `c8507d8` and at HEAD.
- Commit `287805d` ("Planner reads docs/agent-style.md for plans with an agent definition…") introduced it.
- Source: `git -C /home/jaxon/files/claude-config show c8507d8:agents/planner.md | grep -n "agent-style"`; `git log -S"agent definition" --oneline -- agents/planner.md`.

## Pins in the patch files

- Line 25 is the only line in the patched planner.md or researcher.md that names one file for one situation.
- Patch-added lines name the pick tool and general paths only: planner.md L13 (server path), L28 (step 2, `mcp__research-catalog__pick`), L65 ("read these first"), L77–78 (`plans/research/<slug>.md`, the `Answers: ` line); researcher.md L1 ("read these first … earlier research from other projects").
- `planner-mcp/server.py` and `catalog.py` name no research file, project, query or expected answer; they describe the `<project>/plans/research/` pattern (server.py L8, L23, L31; catalog.py L13, L15, L77, L106, L114, L329).
- `patches/files/test/quick/agent-prompts.bats` L163–190 checks the tool's wiring, not an answer. `trial/test_research_catalog.py` holds no agent-definition query.
- Outside the patch: `trial/run_trial.py` L35 holds the qmd trial's fixed query "Review agent definition research in the assistant-agent project…".

## Checks that touch line 25

- No bats test asserts on it, at `c8507d8` or in the patch.
- `trial/write_agent_practices_results.py` L76 holds a row (planner "L20", find "`docs/agent-style.md`", kept); with the line gone the script fails until that row reads removed.
- `trial/make_patch.sh` L15 lists `docs/agent-style.md` only as a patched path.

## Whether the pick can reach such practices without line 25

- `docs/agent-style.md` is not in the catalog: catalog.py L15 and L106 list only `<project>/plans/research/*.md`.
- Files with that content are in it: `~/.cache/research-catalog/research.tsv` L59 (`rag-investigation/plans/research/agent-definition-practices.md`), L86 (`worker-building/plans/research/agent-definition-practices.md`), L76 (`run-agent-skill-improver/…/start-wording.md`).
- Not tested: whether a pick returns them for an ask about an agent file.

## Ways to replace line 25 with a general rule

- A. Delete the line and widen step 2: the pick is called again for each kind of thing the plan builds, and requirements fit the practices that come back. Changes planner.md only (L25, step 2). Recommended: it names no file or situation and uses the tool the patch already adds.
- B. The researcher gets an open question on practices for whatever is being built. Changes planner.md's "Research" section.
- C. A second catalog source (each project's `docs/`). Changes catalog.py L15 and L106 and needs a source per kind of thing.

## Earlier statements by the user

- No earlier "do not mention the agent-definition research" was found in `plans/*.md`, `plans/archive/*.md` or `plans/phone*`; transcripts were not searched.
