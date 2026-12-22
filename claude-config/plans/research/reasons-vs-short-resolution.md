# Settling "a reason with every rule" against short agent text in docs/agent-style.md

Answers: what agent-style rules 4, 20 and 26 and their sources really ask; how to resolve reasons against concision; what replaces the 53-row style table; the exact tie-break sentence for rule 4.

Researcher pass of 2026-12-14, 1:37 PM ET, after round 1, on the user's answer "Research the best resolution for this".

## The rules and their sources

- Rule 4 (line 14): "Give the reason with the rule. One clause saying why is enough." Its source (prompting best practices, "Add context to improve performance") does not ask for a reason with every instruction: context "can give Claude more information about your goals", with one example where the reason changes what the model does.
- Rule 20 (line 64): "Write what is new to the model. A sentence stays when it tells the model something beyond what it knows or can read in the repo, because each paragraph has to justify its token cost." Source: skills best practices, "Concise is key".
- Rule 26 (line 82): "Fixed values get a stated reason. A number, limit or path in a script or prompt has a comment or clause saying why…" Its source is about scripts ("voodoo constants", under "Code and scripts"); "or prompt" goes further than the source.
- Rule 8 (line 26) and rule 22 (line 70) come from the memory page: "Longer files consume more context and reduce adherence"; "remove outdated or conflicting instructions".
- Rule 41 (line 127): "Style limits are defaults with a reason… a hard cap makes prose choppy."
- Rules 1, 10, 16: positive wording with a kept negative saying where and why; named defaults with an escape hatch; a prohibition with its exception and scope.

## Precedence so far

No file records an order of precedence or an exception process. One earlier case, 2026-12-10 (`~/files/run-agent-skill-improver/plans/research/start-wording.md`, "Why this form"): rule 4 against rules 8 and 20 went to brevity ("Rule 4 asks for a reason where it adds information; here it adds none"); the user picked the 51-word Wording A over the 62-word Wording D with the because clause. Commit `c8507d8` added rule 20 without a tie-break. The guide itself has 5 rules with no reason clause (1, 4, 7, 9, 15). Earlier guide edits were made inside the feature commit that used them (`c8507d8`, `8d0271c`).

## Tests

No test reads `docs/agent-style.md` or counts its rules. `test/quick/agent-prompts.bats:194-195` forbids "agent-style|agent definition" in `agents/planner.md` and `agents/researcher.md`. `install.sh` does not install `docs/`. Renumbering rules would break the numbers quoted in `plans/style-table.md` and the research files.

## The author's own practice

Share of sentences with a reason clause at HEAD `4369d7c`: `agents/planner.md` 38 % (68 of 177; median clause 12.5 words), `agents/worker.md` 3 % (5 of 144), `agents/evaluator.md` 1 % (3 of 264). A reason on a minority of rules, never on all.

## The table

`plans/style-table.md`: 2,767 words, 53 rows; 83 of 159 cells read "does not apply"; 17 rows do so in all three columns. About 23 phone pictures or more.

## Resolutions

1. Tie-break in the guide (a reason only where it is new; rule 20 decides): matches rule 4's and rule 20's sources and the precedent; text at about 750 words; the 4 bends become compliance.
2. Every reason kept, one short clause: about 920 words; a fixed clause length is the hard limit rule 41's source warns against.
3. One reason per group: about 900 words; pulls each reason from its rule (against rules 4 and 8).
4. Short text plus a list of bent rules: about 750 plus 100 outside; the conflict stays open for the next text.
5. Reasons moved to comments, the changelog or a reference file: comments are stripped only in CLAUDE.md; a reason the model never reads gives up rule 4's purpose; two pinned because-strings block it.

Recommended: 1, with 4's list reduced to the places where a reason was left out.

## Proof in place of the table

- Keep and update: 2,767 words, 23 or more pictures.
- Changed rows only: about 20 rows, 6–8 pictures.
- A short list, about 1 screen: the word count (1,099 now, about 750 new, 555 before), one line per place a reason was left out and why it is not new to the reader, any rule still broken, the test result.
- Nothing: no proof.

Recommended: the short list, with the full table kept unchanged in the archive.

## The tie-break sentence

Rule 4, heading "Give the reason where it is new", second sentence replaced (rule numbers stay):

"A rule carries one clause saying why where the model would otherwise apply it too widely, too narrowly or without knowing how to tune it, and goes without one where the reason is plain from the rule itself, the repo or what the model already knows, because rule 20 decides when the two pull apart."

Rule 26: "in a script or prompt" becomes "in a script (a comment), or in a prompt where rule 4 calls for one".

Tests touched: none. A `CHANGELOG.md` line under `## Unreleased`. Recommended as a change of its own, apart from the trial patch, because the tie-break governs every later agent text and the trial patch may be discarded.
