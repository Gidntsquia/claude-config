# Earlier agent-definition practices applied to the evaluator rewrite (2026-12-17)

Answers: which earlier agent-definition practices apply to rewriting evaluator.md, which agent-style rules the current evaluator.md breaks and where, how to rewrite a mature agent file without losing behaviours.

Researcher run 2026-12-17, about 12:11 AM ET, from files on disk only (no web). Sources are named per line.

## Practices the earlier files agree on

- Structure and order: role sentence first, the most important instructions near the top, ordered work as a numbered list with one sentence per step, paragraphs or sentences over 80 words split into lists (`~/files/claude-config/docs/agent-style.md` rules 2, 38, 42; rag-investigation `prompt-refinement.md` "Paragraphs and sentences over 80 words").
- Role line: one opening sentence saying what the agent is (assistant-agent `A-anthropic-docs.md` RULES 1; worker-building `agent-definition-practices.md` R1; agent-style rule 42).
- Reasons beside rules: one clause of reason only where it is new, meaning a reader without it would act wrongly or have no basis for a case the rule does not name (agent-style rule 4; claude-config `reasons-vs-short-resolution.md` "The tie-break sentence").
- Length: every line costs attention on every task; write only what the model cannot find in the repo; each rule in one place; a fix rewrites the existing sentence so the file does not grow (A-anthropic-docs RULES 8, 9; agent-style rules 8, 20; worker-building "Form of a fix").
- Positive wording: say what to do; keep a negative only where the positive form loses the limit, with scope and exception in the same sentence; no CAPS, MUST or "critical" (agent-style rules 1, 5, 16; prompt-refinement "Negative wording").
- Examples: in `<example>` tags; 3–5 work best; positive examples steer better than "don't" lists (agent-style rule 42; A-anthropic-docs "Smaller points"; assistant-agent `E-concision.md` E-9).
- Fixed numbers: each has a stated reason; a count is a default with its reason and a hard cap only where a script or screen enforces it (agent-style rules 26, 41; prompt-refinement "Fixed numbers").
- Scripted strings: a fixed literal is kept only where a script or another agent reads it; elsewhere a named default with an escape hatch (agent-style rule 10; prompt-refinement "Scripted strings and who reads them").
- Frontmatter: documented fields only; description is one clause; launch command belongs in READMEs; state `effort` (agent-style rules 6, 7, 9, 14).
- Tool lists: set limits with `tools` because they are enforced while prose is only requested; one job per agent with least access; document each helper like a tool (agent-style rules 24, 25, 34, 39; evaluator-building `agent-design.md`).
- Hooks versus prose: anything that must happen every time goes in a hook, deny rule or setting; helper failures are fixed in the script (clear exit and one line), not by added prose (agent-style rule 23; A-anthropic-docs RULES 13).
- Skills and scripts: long procedures move into a skill loaded when needed; point to the source; say whether a script is run or read; references one level deep (agent-style rules 27, 28, 29, 37). Limit seen before: only 80–150 words of a planner text could move, because most of it was questions only the agent can ask (claude-config `agent-text-concision.md` "Approaches" 4).
- Others: name routine steps that need no approval; a finish-the-task line naming the allowed stops; review against the plan, no nitpicks; final reports stand alone; one term per concept; no dated text; evaluations first (agent-style rules 15, 17, 18, 32, 33, 36, 40).

## Disagreements and how later files resolved them

- Reasons versus concision: older files ask for a reason per rule; later files settled on "a reason only where it is new; rule 20 decides". Evidence: a reason added to a direct instruction changed compliance by nothing (78.0% vs 77.2%, arXiv 2611.04367, 86 tasks); the user chose a 51-word wording over a 62-word one with a because-clause.
- Word targets: no source gives a sound word count. Resolution: give a cutting rule, report the count afterwards, treat any ceiling as a default (claude-config `trial-text-length-justified.md` "Target").
- Exact commands in the agent file versus pointers: not encoded as a rule; the earlier recommendation was to name only the skill and keep the path in SKILL.md.

## The style guide

`~/files/claude-config/docs/agent-style.md`, 42 numbered rules. `agent-design.md` (2026-11-15) recorded only 9 and is stale. No test enforces the guide. Rules a long interactive agent most often breaks: 1, 2, 4, 5, 8, 16, 22, 26, 32, 41 (planner audits), plus 6, 7, 33 (evaluator.md).

## Asking the user

Act without asking on one clear action that can be undone, and say how you read the order in the same line. Ask only before hard-to-undo actions, with one yes/no question and the safer option. At most one question per turn, the one whose answer changes most, with a default. Do not ask what you can look up. A one-step correction changes only that thing. At most one proposal per turn, last, at a task boundary; a declined one stays dropped. Partner ideas: adopt the user's names, push back once with evidence, ask fewer questions as "your call" answers pile up. The user leads (agent-style rule 11). (assistant-agent `B-dialogue-design.md` rules 1–23 and Part 2; A-anthropic-docs RULES 10, 11, 23, 24; E-concision E-3, E-14.)

## Human judgement in an evaluation loop

Calibrate a model judge to the person: few-shot anchors (6–10 of the user's accepted and rejected outputs, each with a one-line critique), a calibration gate, the person's sign-off on the kept best. A per-round page shows the kept output beside the references and the previous kept output, the judge's findings, cost and time, and the judge's score on a fixed anchor set (movement means drift). (claude-config `human-judgements.md` "C."; `loop-proof.md` "B.")

## Measured numbers

- Length versus adherence: claude-opus-4 follows 100/94.6/67.9/44.6% of 10/100/250/500 instructions, earlier ones favoured (arXiv 2507.11538); 13.9–85% loss as input grows (2510.05381); context files raise cost over 20% without improving success (2602.11988). Guidance: CLAUDE.md under 200 lines, SKILL.md under 500, HumanLayer under 300 lines.
- Reasons: 78.0% without, 77.2% with. Share of sentences with a reason marker in Anthropic's own prompts 0–8%; evaluator.md 1% (3 of 264) at 4369d7c.
- Examples and judges: Anthropic recommends 3–5 examples; a judge with rationales beats one with examples alone (2406.11629); a judge's pass rate rose 0.72 → 0.94 while true accuracy stayed 0.20 (2607.05904).
- Earlier rewrites here: the assistant agent went 268 → about 125–130 lines with 39/39 replay passing.

## Faults earlier rewrites ran into

1. Tests pinned to exact wording that a rewrite must keep or change in the same commit.
2. A trial script required every kept row's `find` string to appear in the new file.
3. Behaviours lost when an old text was cut back (the skip rule, the "Not this" follow-up).
4. Rules added beside old ones, so the file grew.
5. Lines that prescribed the habit the user disliked; the fix was to remove the line.
6. A 53-row style table cost 23 or more phone pictures; replaced by a one-screen proof list (word count, places a reason was left out, rules still broken, test result).
7. The worker eval found no variant better than the current worker.md (slim was within noise).

Stored harness rows: evaluator 46 passes of 69 runs, evaluator-slim-aggressive (140 lines) 5 of 8, evaluator-slim-moderate 3 of 3 (pass field guessed; confirm with `--report`).

## Checklist for the rewrite (ranked)

1. Inventory every behaviour and every pinned string before cutting.
2. Open with a role sentence; put what it must get right first.
3. Description is one clause; launch commands move to the README.
4. Ordered work as a numbered list, one sentence per step; split anything over 80 words.
5. Plain wording, no CAPS.
6. Positive wording; each kept "never" has scope and exception.
7. Reasons only where new.
8. One place per rule; one term per concept.
9. Each fixed number gets a reason or becomes a default.
10. Scripted strings only where a test or agent reads them.
11. Questions: act on undoable steps, ask about the one thing that changes most, offer a default, do not ask what can be looked up.
12. Name the routine steps taken without asking, and the stops.
13. Enforce must-always limits with `tools` or hooks, not prose.
14. Document helpers like tools in one place, or move them into a skill or reference file.
15. Positive `<example>` blocks of a good question and a good EVAL screen.
16. Judge against the plan, no nitpicks.
17. Stand-alone hand-offs.
18. Remove dated text (Deadlock, "VS Code is retired", "when the tool is not listed yet").
19. The file does not grow: rewrite, do not add.
20. Run evals old against new before swapping.

## What the current evaluator.md breaks

File: `~/files/claude-config/agents/evaluator.md`, 274 lines on disk.

- Rule 5 (CAPS): L19 "YOUR", L29–30 "EVERYTHING/EVERY/ONLY", L36–37 "EVERY/FIRST/NEXT/ONE", L41 "LAST", L42 "EVERY", L82 "ONLY".
- Rules 1, 16 (bare "never"): L12, 19, 46, 56, 60, 65–66, 69, 72, 85, 93, 147, 189, 194, 198, 203, 213, 221.
- Rules 6, 7: the L3 description holds the launch commands and "Never fixes code".
- Rules 2, 8 (steps over 80 words): step 5 L29–35, step 6 L36–44, step 8 L47–52; L51 is one sentence of about 150 words.
- Rule 8 (repeats): the failed-open rule at L31, L41, L71–75; the 25-word limit at L151 and L196; the phone exclusions at L26–27 and L136.
- Rule 26 (numbers without reasons): L13 "ten minutes and fifteen commands", L72 "Retry twice", L176 "every 20 seconds", L231 "about five amendments", L251 "Up to five", L273 "Under 60 lines".
- Rule 33 (dated text): L76 Deadlock, L99 VS Code retired, L51 "when the tool is not listed yet".
- Rule 42: no `<example>` blocks.
- Rule 32: item/thing/window for one thing; spec/PLAN.md for one thing.
- Rule 10: the L35 readiness question and the L201 banned-phrase list.
- L14 bans commits and pushes in prose.
- Against B-dialogue rules 1 and 3: the L35 readiness gate and the L45–46 conflicts round add question turns with no default.

Pinned strings to keep unless the harness changes with them: `Works` / `Doesn't work` / `Not what I meant` (T1, 5d); the readiness text (T6).

## Rewriting a mature file without losing behaviours

1. Inventory: every rule and pinned string, and the tests and scripts that read them.
2. Map behaviour by behaviour: a table marking each earlier rule kept, applied or removed with the reason.
3. Start from the old wording with small fixes and add each new behaviour back in one sentence, because cutting first lost behaviours before.
4. Compare old and new runs (`bats test/quick` plus `evaluator_eval.py` old against new, `--runs 3` on e1 and e2). The scripted persona checks no question quality, so the question and ship changes need a replay or a new case on top.

Proof shown to the user: a one-screen list (word count, reasons left out, rules still broken, test result), not a full table.
