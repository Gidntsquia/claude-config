---
paths:
  - "skills/judge-loop/**"
  - "skills/judge-loop-setup/**"
  - "skills/judge-loop-pilot/**"
  - "agents/planner.md"
---

# The judged loop and the planner's skills for it.

- Judged loop (`skills/judge-loop/`, hidden by `disable-model-invocation: true`): `scripts/judge-loop.py` reads the `## Judged loop` section of the project's `plans/PLAN.md` (found from the working folder upward) and keeps everything in `plans/loop/` (`state.json`, `results.tsv`, `round-<n>/cand-<k>/out/`, `anchors/`, the project's own copies of the two prompts, `page.html`). Judges run in `~/.cache/judge-loop/j<k>`. Its tests use the stand-in `test/fixtures/judge-loop/claude`, whose replies are set by tokens in the judged text (`MAJORS=`, `REJECT=`, `SEQ=`, `GARBLE`).
- The planner's judged-loop rules are two more hidden skills, `skills/judge-loop-setup/` (modes, time-limit menu, the section's lines) and `skills/judge-loop-pilot/` (pilot plan, replan steps, `Rejected:`/`Accepted:` lines). `agents/planner.md` names only the setup skill, by its `~/.claude/skills/…` path, and reads it with Read: `skills:` preload does not load under `claude --agent`, and no setting lists a skill for one agent. A new skill folder needs `./install.sh` before `./install.sh --check` passes.
