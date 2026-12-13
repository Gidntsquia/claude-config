# phased-plan: the evaluator's steps

A plan with a `## Phases` section is built one phase per fresh worker session. A launch prompt of `phase <n>` (or
`phase <n> phone`) is a look at one built phase, which the user chose when the plan was written; this file is all of the
`phased-plan` skill such a look needs: do not load `SKILL.md`. Run every command from the project root.

```
python3 -I ~/.claude/skills/phased-plan/plan.py status       # each phase's state, then the next step
python3 -I ~/.claude/skills/phased-plan/plan.py brief <n>    # phase <n>'s goal, requirements and criteria
```

1. Run `plan.py brief <n>` and `plan.py status`. When status shows no passed checkpoint for phase <n>, write no EVAL.md:
   say the phase is not built yet and end with the next lines for agent `worker`, prompt `phase <n>`, run false.
2. Judge only that phase's criteria, the ones the brief lists under the phase, the Amendments it lists for the phase,
   and the Ask inside one item as usual: that item asks whether what the phase's `Ends with` line names does what the
   user wanted, and may carry the Ask's own question beside it as a second question in the same AskUserQuestion.
   Later phases are not built yet, so they get no check and no question. An amendment you add in a phase look starts
   its criterion with the requirement it changes (`- [ ] R5: ...`), because the brief shows an amendment only to the
   phases whose requirements it names, and one that names none to every phase.
3. Write `plans/EVAL.md` as usual, with the verdict `continue` when every criterion of the phase passes (else `rerun
   worker` or `replan` as usual), and the line `Phase: <n>, checkpoint passed <YYYY-MM-DD HH:MM> ET` below the verdict
   (after the `phone path` and `no-flash:` lines when they are there; `plan.py` finds it on any line), with the date and time `plan.py status` shows for that phase (`2026-12-13 15:04`), because the worker's status
   reads it to know which checkpoint you looked at. Then run `plan.py status`: for `rerun worker` its `next:` line must
   be `phase <n>: fix what plans/EVAL.md lists...`, for `replan` the planner, for `continue` the next phase or its
   research; when it still names `evaluator "phase <n>"`, your `Phase:` line does not match the record, so correct it
   from `status` before you hand off.
4. For `continue`, run `plan.py status` and hand off to what its `next:` line names (`next: phase <k>` is agent
   `worker`, prompt `phase <k>`), with run true for a worker's
   `phase <k>` and for `planner "phase <k>"`, so the next session starts as soon as the user's look is written down. The pane is replaced 2 s after that call returns, so `evshow.sh end`, closing what you launched and
   the final message's text all come before it, and the call is the last thing you do (when the tool is not listed,
   run the Bash fallback from the project root: `~/.claude/skills/run-agent/scripts/run-agent.sh --next worker "phase <k>"
   --run`). For `rerun worker`, agent `worker`, prompt `.`,
   run false, so the user reads the eval first (that worker takes the fix from `plan.py status`, not from its prompt); for `replan`, as usual.

A second look at the same phase archives the first one's EVAL.md as `plans/archive/EVAL-<date>-phase<n>-<HHMM>.md`
and does not read it: the brief's Amendments carry what it found. Copies of the checkpoint's data go in a `mktemp -d`
folder outside the project, removed before the hand-off, so the next phase's checkpoint starts clean.

A phase look on the phone takes both words: `phase <n> phone`. The final evaluation (prompt `.`) judges every criterion as
usual; a checkpoint record in `plans/CHECKPOINTS.md` is the worker's claim, not evidence. A final evaluation after a fix
round judges everything again, its archived EVAL.md unread, and `ship` ends with no hand-off lines.
