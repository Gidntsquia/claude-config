# Eval — 2026-12-07 — An audit of the autopilot system and its proof run 1207-aa23
Verdict: replan
no-flash: PASS (14 window(s) hidden before first paint, max exposure 0 ms, 5780 zlog samples over 577.9 s, 14 run window(s) never on-screen before their show)

## Fix next
1. The audit is accepted. What it found is the problem: pruning never ran (Saved: $0, b2 and b3 finished first). The user wants this redesigned.
2. Checkers were never used (Findings: 0, Sent back: none). The user says "the system isn't working as intended".
3. Reseed from the best was not exercised; the user is "not happy" about that.
4. The user wants the planner to sort the research into key areas to improve, and to follow Anthropic guidance more closely next round.

## Criteria
- [x] Done 1 / R1–R3 Aims, The app — PASS — user (Aims): "Yes. I;m not happy that the reseed from the best approach was not used here. Analyze the results now for me"; user (The app): "Works". shown: 12781250 Audit-Aims-13b535 / hidden: 12781250 312 312; shown: 592392 Audit-App-13b535 / hidden: 592392 1688 1688
- [x] Done 1 / R4–R5 Pruning — PASS (the screen is right; the system failed) — user: "Pruning clearly didn't work-- it never even ran. This must be sent back to the planner". shown: 527286 Audit-Pruning-13b535 / hidden: 527286 969 969
- [x] Done 1 / R6–R7 Checkers — PASS (the screen is right; the system failed) — user: "This clearly didn't work either-- the checkers weren't used at all, which means the system isn't working as intended". shown: 1706670 Audit-Checkers-13b535 / hidden: 1706670 1000 1000
- [x] Done 1 / R8–R9 — PASS — AUDIT.md: Inefficiencies has Answer: yes, 5, then Waste 1–5 with amounts; Design has 6 step lines with autopilot.py:line (the "## Design" heading appears twice).
- [x] Done 3 / R10–R12 — PASS — 70 "read 2026-12-07"; Links A–K each once; Named, not read line 276; user (Anthropic): "Looks good. We need to align ourselves with the Anthropic guidance better in the next round"; user (Systems): "This research was fruitful. There are a large number of improvements we need to make to our system. I want the planner to synthesize the research for me into key areas to improve". shown: 1641076 Audit-Anthropic-13b535 / hidden: 1641076 1469 1469; shown: 1180516 Audit-Systems-13b535 / hidden: 1180516 1078 1078
- [x] Done 2 / R13–R14 — PASS — recompute.py printed $13.91 and 443,788 interactive tokens (418,500 reported, MISMATCH 25,288); AUDIT.md lines 16–17 hold both Mismatch: lines.
- [x] Done 4 / R15–R16 + Ask — PASS — user: "Works"; git status --short is empty in both folders. shown: 1246294 Audit-Changes-13b535 / hidden: 1246294 843 843
- [x] R17–R20 — PASS — every line `- Label: value`; 16 pictures 780 wide, tallest 1490; banners `AUDIT 1207-aa23 - n of 16`; 0 "UTC".
- Timing: evshow history printed no `elapsed` or `question emitted` lines this run. The first show (15:53) had broken images (file:// Linux paths in Firefox on Windows), so I rebuilt the pages with the pictures copied beside them and showed them again.

## User said
- "It's not loading. Try again"
- "Yes. I;m not happy that the reseed from the best approach was not used here. Analyze the results now for me"
- "Pruning clearly didn't work-- it never even ran. This must be sent back to the planner"
- "This clearly didn't work either-- the checkers weren't used at all, which means the system isn't working as intended"
- "Looks good. We need to align ourselves with the Anthropic guidance better in the next round"
- "This research was fruitful. There are a large number of improvements we need to make to our system. I want the planner to synthesize the research for me into key areas to improve"
