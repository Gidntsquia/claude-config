# Spec: An audit of the autopilot system and its proof run 1207-aa23, as phone screens of Label: value lines

## Ask
"Review the autopilot system. It seems to have worked, but I want you to audit the process itself. Did we succeed in our aims? Did the pruning work properly? Did the checkers actually find any issues with the builders work, and did the builders fix those things? Do you notice any inefficiencies? Does the system make sense? Does the system align with our research on AI agents, additional online research on other similar systems, and the latest Anthropic guidance?"

- What you hold at the end: "Audit report in the format of the autopilot system; that is, phone sized screens with no AI prose". Reading confirmed: "Yes, as read (Recommended)" (780 px wide screen pictures, every line `Label: value`, the only sentences are quotes of yours, one screen per question, a last screen of proposed changes, nothing in the agents or autopilot.py changed).
- Aims to score against: "Cost and time against the first run", "The process fixes you chose", "Is the merged app actually good"
- Pruning: "Yes, stopping the other builders (Recommended)"
- How you tell the audit is right: "Outside sources linked and dated", "Numbers recomputed, not copied"
- Is the merged app good: "I judge from the gallery"
- Checkers: "This run, said plainly (Recommended)"
- Outside comparison: "Option 1 and option 3". Reading confirmed: "Yes, but more than 4 systems".

From the eval of 2026-12-07 (archived):
- "I want to do a full autopilot proof run now" (done: run 1207-aa23)
- Still open there: Done 3–5 / R12–R16, R19, not run by the evaluator; decides: `test/run --only autopilot`

## What to build
"Review the autopilot system. It seems to have worked, but I want you to audit the process itself. Did we succeed in our aims? Did the pruning work properly? Did the checkers actually find any issues with the builders work, and did the builders fix those things? Do you notice any inefficiencies? Does the system make sense? Does the system align with our research on AI agents, additional online research on other similar systems, and the latest Anthropic guidance?" The purpose, in the user's words: "audit the process itself", delivered as an "Audit report in the format of the autopilot system; that is, phone sized screens with no AI prose".

## Done when
1. The user scrolls the audit pictures on a phone and finds, for each of the six questions, a screen whose first line under the title is `Answer:` with the value this plan gives (R1–R12).
2. Every dollar, token and second on the screens equals the output of the recompute script run on the run's logs, and each difference from the run's own report is a `Mismatch:` line (R13–R14).
3. Every line about Anthropic guidance or another system ends with a link label and "read 2026-12-07" (R10–R12).
4. The last screen lists the 10 proposed changes, and `git status --short` is empty in the claude-config clone and in `/home/jaxon/files/mcps-assignment-creator-2` (R15–R16, R20).

## Facts
Research ran after round 3, because the audit's findings are inputs the screens are written from; tier repo and external, three researchers.
- Run 1207-aa23's timeline, stop times, checker k1, k2 and k3, recomputed figures, process fixes, gallery, wastes, baseline comparison and unreported problems: `plans/research/autopilot-audit-run.md`, each under its own heading.
- The 10 proposed changes, ranked: `plans/research/autopilot-audit-run.md`, "Proposed changes for the last screen".
- The system's 15 design choices, rule breaks, file-against-script differences and the six steps that cannot do what they are for: `plans/research/autopilot-audit.md`, each under its own heading.
- Anthropic guidance, 6 other systems, evidence, the 12-choice table and the link labels A–K: `plans/research/autopilot-audit-outside.md`, each under its own heading.
- Run folder: `/home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/`; baseline: `plans/auto/baseline.json` beside it (seen 2:55 PM ET).
- `phone-shot.sh <out> md <file>` makes 780 px wide parts and starts a part at each `<!-- part -->` line (AGENTS.md).
- Unverified: page content of Cursor best-of-n, Codex cloud, Jules, Devin, OpenHands, Factory, Amp, Conductor, vibe-kanban, claude-squad; search snippets only, no page opened (call budget); both outcomes built: requirement 12.

## Requirements
Parts from: "Did we succeed in our aims? Did the pruning work properly? Did the checkers actually find any issues with the builders work, and did the builders fix those things? Do you notice any inefficiencies? Does the system make sense? Does the system align with our research on AI agents, additional online research on other similar systems, and the latest Anthropic guidance?"

A. Aims: serves done-check 1
1. (user, "Cost and time against the first run") Screen "Aims": `Answer: partly`; one line each for dollars, tokens, asking, waiting, working, wall as `<1207-aa23> (was <1206-ebd5>)`, and a `Why:` phrase from "Against run 1206-ebd5".
2. (user, "The process fixes you chose") Same screen: `Start without me: happened, waiting 25 s`; `Checks that don't depend on chance: partly, c13 c16 c17 call the model`; `Stop at first pass: happened, saved $0`; `Reseed from the best: not exercised`.
3. (user, "I judge from the gallery") Screen "The app": `Answer: yours, from the gallery`; per gallery item `Input:`, `Output:`, `Pictures:` path; then `Checks: 18 of 18 on main` and the 18 `short` names.

B. Pruning: serves done-check 1
4. (user, "Yes, stopping the other builders") Screen "Pruning": `Answer: no, it ran as written and saved nothing`; lines for b1, b2, b3 finish times, the stop time, dollars and seconds each stopped build had spent, `Saved: $0`, `Rule:` with file and lines.
5. (default) Same screen: `Stopped builds passed: b2 18 of 18, b3 18 of 18`; `Still checkable: branches auto/1207-aa23/b2, b3`; `Judge: did not run`.

C. Checkers: serves done-check 1
6. (user, "This run, said plainly") Screen "Checkers": `Answer: not exercised`; `Findings: 0`; `Verdict: pass`; `Sent back: none`; `Rounds: 1`; one `Note:` line per k1 note, quoted; `Notes acted on: none`.
7. (default) Same screen: `Checker ran:` the k1 commands as short names; `Clean checkout: yes`; `k2, k3: killed at 2:03 PM ET, about $1.36 not in the report (estimate)`.

D. Inefficiencies: serves done-check 1
8. (default) Screen "Inefficiencies": `Answer: yes, 5`; one line per waste from "Top 5 wastes" with its dollars or seconds; then `Left out of the $13.91:` one line per item; `Not a waste:` two lines.

E. Does it make sense: serves done-check 1
9. (default) Screen "Design": `Answer: partly`; one line per step under "Steps that cannot do what they are for" as `<step>: <cause, 8 words at most>, <file:line>`; `Tests with a real model: none`; `Fault patches: none`; `Rules broken: R2, R3, R6, R8`.

F. Alignment: serves done-checks 1 and 3
10. (user, "Option 1 and option 3") Screen "Anthropic guidance": `Answer: 8 agree, 2 differ, 2 no guidance`; the 12 choices as `<choice>: agrees | differs | no guidance, <label>, read 2026-12-07`; a `Links:` block mapping labels A–K to addresses.
11. (user, "Yes, but more than 4 systems") Screen "Other systems": the 6 systems, each with `Attempts:`, `Differ by:`, `Verifier:`, `Pick:`, `Merge:`, link label and date; then per choice 3, 6, 8 a line `Same as:` and `Unlike:`.
12. (default) Same screen: `Our research: 7 warnings not followed, 1 addressed` with one line per item of "Repo research against the system"; `Named, not read:` the ten unverified system names on one line.

G. Trust in the audit: serves done-check 2
13. (user, "Numbers recomputed, not copied") `plans/audit/1207-aa23/recompute.py` reads the run's `logs/`, `state.json` and the three interactive JSONL files and prints dollars, tokens per job, interactive tokens and the four times; screens take numbers from its output only.
14. (user, same) Where recompute output differs from `state.json` figures, the screen holding that number adds `Mismatch: <what> reported <x>, recomputed <y>`; with no difference on a screen, no such line.

H. Proposed changes and form: serves done-check 4
15. (user, "Yes, as read") Last screen "Proposed changes": the 10 items in their ranked order, each `<n>: <change, 12 words at most>, <file>`; last line `Built: none`.
16. (user, same) Nothing outside `plans/audit/1207-aa23/` is created or edited.
17. (user, "phone sized screens with no AI prose") `plans/audit/1207-aa23/AUDIT.md` holds the screens; every line is `- Label: value`; values are numbers, names, paths, links or phrases of 12 words at most (assumed); full sentences appear only as the user's quoted question under each title.
18. (default, from EVAL_NOTES) Each screen begins with a banner `AUDIT 1207-aa23 - <n> of <N>`, then its title; a screen that would pass 1688 px continues on a next screen with the same title and "(continued)".
19. (default) Pictures: `plans/audit/1207-aa23/audit-p<n>.png`, 780 px wide, made by `phone-shot.sh` from AUDIT.md with a `<!-- part -->` line before each screen; no line or table row split across two pictures.
20. (default) All clock times on the screens are ET.

also, built after the above: on the last screen, `Open from last eval: test/run --only autopilot not run by the evaluator`.

## Constraints
- Stack: what the repo has: Python 3 standard library for `recompute.py`, `~/.claude/local-tools/phone-shot.sh` for the pictures. No new dependency.
- No file under `agents/`, `skills/`, `test/`, `docs/` or the project `/home/jaxon/files/mcps-assignment-creator-2` is edited; `plans/` is gitignored, so no CHANGELOG line and no test run are due.
- No model session is started: no builder, checker or judge is run for this audit.
- Words on the screens follow the run report's style: no internal ids beyond the run id and b1–b3, k1–k3, c1–c18, which the screens define on first use as `Builder`, `Checker`, `Check`.

## Acceptance criteria
- [ ] Done 1 / R1–R3: pictures of "Aims" and "The app" show `Answer:` first, six `(was …)` lines, four process-fix lines, 4 gallery items, 18 check names.
- [ ] Done 1 / R4–R5: "Pruning" picture shows `Saved: $0`, both stopped builds at 18 of 18, the rule's file and lines.
- [ ] Done 1 / R6–R7: "Checkers" picture shows `Findings: 0`, `Sent back: none`, four quoted notes, `Notes acted on: none`.
- [ ] Done 1 / R8–R9: "Inefficiencies" shows 5 ranked lines with amounts; "Design" shows 6 step lines with file:line.
- [ ] Done 3 / R10–R12: `grep -c "read 2026-12-07" AUDIT.md` is at least 18; the `Links:` block has A–K; 6 systems listed; the "Named, not read" line present.
- [ ] Done 2 / R13–R14: `python3 plans/audit/1207-aa23/recompute.py` prints $13.91 and 443,788 interactive tokens; AUDIT.md has the `Mismatch:` line for interactive tokens (418,500 reported).
- [ ] Done 4 / R15–R16: last picture shows 10 numbered changes and `Built: none`; `git status --short` empty in both folders.
- [ ] R17–R20: every non-blank, non-comment, non-heading line of AUDIT.md starts `- ` and holds `: `; every picture 780 px wide and at most 1688 tall; banner at the top row of each; no "UTC".
