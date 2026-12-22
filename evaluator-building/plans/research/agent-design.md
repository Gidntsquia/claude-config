# Agent-design research: where it is and what it says for this fix

Researcher report, 2026-11-15 16:43–16:44 ET. The user confirmed both sources as the standard ("Yes, both").

## Where it is
- `/home/jaxon/files/assistant-agent/plans/research` (1040 files, newest 2026-11-14). `A-anthropic-docs.md`: 28 agent-design rules quoted from Anthropic pages. Also `B-dialogue-design.md`, `C-transcript-audit.md`, `D-live-audit-2026-11-06.md`, `E-concision.md`, `F-word-audit-2026-11-06.md`, `G-secretary-map.md`, `R12-pairs.md`; the replay folders make up most of the file count. Only the headers of B–G were read.
- `/home/jaxon/files/claude-config/docs/agent-style.md` (31 lines, 9 rules; linked from `README.md:83`). No numeric line limit for agent files.
- The wiki (`/home/jaxon/files/claude-config/wiki`) has no agent-design page; `Workflow.md` line 81, "## The evaluator (`agents/evaluator.md`)", covers the evaluator.
- Other candidates, not the agent-design research: `pogo-gbl-team-generator/docs/research`, `run-agent-skill-improver/plans/research`.

## Rules
From `A-anthropic-docs.md` "RULES" (rule numbers as in that file):
- #4 give the reason with each rule.
- #5 plain wording, not caps or MUST.
- #6 say what to do, not what to avoid.
- #8 "Only write down what Claude can't find".
- #9 keep it short, "every line costs attention".
- #13 rules that must hold every time go in hooks or permissions, not prose.
- #15 "gain 'ground truth' from the environment at each step".
- #21 report failures with the real error instead of working around them.
- #22 errors "specific and actionable".
- #25 cap retries at 2–3.
- Smaller points: document helper scripts like tools, "extremely detailed descriptions" covering use, when not to use, and caveats.
From `agent-style.md`: #3 the colleague test; #5 (line 17) plain wording; #8 (line 26) "One place per rule", so the file stays short.

## What they mean for this fix
- #13: the fix lives in the helper scripts (detect a blank page or missing window, exit non-zero, clear message), not in added prose.
- #22: each helper failure prints one specific line naming the cause.
- Tool-description point: `evaluator.md` describes each helper once, with its output lines and exit codes (incl. game-guard exit 3).
- #15: after each open, the result is read from the helper's own output (`shown:` line), not assumed.
- #21, #25: retries capped, then the user sees the exact error.
- #4, #5, #9, one place per rule: each added line has a one-clause reason, plain wording; the file stays at or under 211 lines.
- `C-transcript-audit.md` line 96 records a tool reporting "done" while nothing closed: the same pattern as a helper returning without a window.
- claude-config documents no eval harness for agent changes; the one in use is `~/files/agent-eval-experiment/evaluator`.
