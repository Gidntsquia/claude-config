# Agent-definition practices from the assistant-agent project (researcher, 2026-11-16 11:58 PM ET)

Source: `/home/jaxon/files/assistant-agent/plans/research/` — `A-anthropic-docs.md` ("RULES", 28 rules quoted from Anthropic docs), `C-transcript-audit.md` (PART 2 patterns, PART 3 audit), `E-concision.md`, `F-word-audit-2026-11-06.md`. Not read: `B-dialogue-design.md`, `D-live-audit-2026-11-06.md`, `G-secretary-map.md`. The rules are cited guidance; none was tested alone. Only the rewrite as a whole was measured (fewer reply words, 39/39 replay).

## Practices
- R1: "Even a single sentence makes a difference" (open with a one-sentence role).
- R2: the agent body "replaces the default Claude Code system prompt entirely"; restate the defaults still needed.
- R3: write for "a brilliant but new employee who lacks context".
- R4: "Give the reason behind each directive … Claude can generalize from the explanation."
- R5: plain wording, no CAPS or MUST: "piling on emphasis mostly makes Claude over-apply the rule."
- R6: "Tell Claude what to do instead of what not to do."
- R8: "Only write down what Claude can't find by reading the repo."
- R9: "every line in it takes a little of Claude's attention on every task".
- R13: rules that can never bend go in hooks or permissions: "Claude is allowed to decide a guideline doesn't apply."
- R17: "Treat a text-only end of turn as a report rather than as proof the task is done."
- R21: "if any of the tests are incorrect, please inform me rather than working around them."
- R23: "name the stops you do want"; "keep going" lines "are more likely to cause over-work than fix a stall."
- R25: cap retries at "two or three automatic continuations."
- R27: say "what done looks like".
- C P3: "the work is yours. When a tool fails, try the other route … If it still fails, report the call, its reason, and what you will do next." Every C rule ends "Reason: …".
- C PART 3: cut a 268-line body to about 125-130; counted 29 "never" lines, "Most of these can be stated positively"; one line "prescribes the habit the user disliked" and the fix was to rewrite or remove that line, not add one.

## What it says hurts
- CAPS and MUST (over-applied rules), "keep going" lines (over-work), stacked prohibitions and "Never" sections, lines that prescribe the disliked habit, extra lines that cost attention on every task.
- Pace instructions: the research says nothing for or against.

## Form of a fix for the diagnosed stop
- From the research: rewrite the sentence that lets the stop happen instead of adding a rule; one or two plain sentences that say what to do, followed by a reason; no caps, no MUST, no "never" list, no "keep going" line; the file does not grow.
- Researcher's inference (not from the research): place it where the definition handles the final message or a judge loop; check whether an existing line makes "cannot converge" or "not done" read as a valid ending (R21's "tests are incorrect" exit and R25's retry cap may be what the worker leans on) and rewrite that line. Model wording: "A failing verdict is the next task, not a blocker: fix the top item, commit and rerun. Reason: verdicts change between rounds, and only a passing run ends the task."
