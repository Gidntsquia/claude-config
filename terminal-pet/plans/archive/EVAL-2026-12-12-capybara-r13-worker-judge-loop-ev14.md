# Eval — 2026-12-12 — Capybara round 13: a worker/judge loop that keeps only measured gains
Verdict: replan
phone path

**Answer:** The work goes back to the planner, because after watching the pet live you want the visit and the motion fixed, which this plan does not cover.

## Fix next
**Answer:** Three things you saw live come first, starting with the capybara's visit.

1. The capybara does not look right when it visits another pet.
2. The capybara's animations feel unnatural and stilted when they play, even though each still frame looks good.
3. Some of the breeds are drawn with no eyes.

## Criteria
**Answer:** All five criteria pass, and you said the seated pose looks good in a still.

- [x] You saw the pet's seated pose under the sitting photo and, asked whether the loop fixed the contorted sit by itself, you said "Looks good, I want to see it live now". <!-- PASS Ask; plans/phone/01-ev14-sitting.png 780x1526 -->
- [x] The results table still keeps only falling scores (15, 12, 11, 8, 5, 0), main holds the kept versions, and nothing in the loop's files changed since the last eval. <!-- PASS Done 1 / R1-R5; keep rows 64aee25 15, 1925c64 12, 52cc698 11, 1343c9a 8, cfc7eca 5, ad8895e 0; git log b99860c..HEAD = 187ee9e only; git diff --stat b99860c HEAD -- plans/r13 and the two prompts: empty; plans/ev14_checks.out -->
- [x] The judge instructions still hold neither "three" nor "rejected", and the log still opens with the failed calibration and ends in a pass. <!-- PASS Done 2 / R6-R9; three: 0 rejected: 0; last line "PASS | round 12.1 | ad8895e | 2026-12-12 01:38 ET"; calibration and hashes as in plans/archive/EVAL-2026-12-12-ev13.md, files unchanged since -->
- [x] The ranking, overall sentences, seated targets and posture lines found in the last eval are unchanged, and no worker run is scheduled. <!-- PASS Done 3 + Done 4 / R10-R16; git status clean on main at 187ee9e; run-agent jobs: "no scheduled runs"; REPORT.md present -->
- [x] The tests, the lint check and the format check all pass, both in a shell set up the way yours is and in a clean one, and the ten strips were saved after the passing version. <!-- PASS R17; scripts/check.sh after sourcing ~/.cargo/env: rc 0, "test result: ok. 144 passed; 0 failed; 1 ignored"; literal cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check in a clean env: rc 0, 144 passed; strips 01:40:26-01:40:32 ET against ad8895e at 01:21:46 ET; pet code unchanged since ad8895e (git diff --stat ad8895e HEAD -- src empty); plans/ev14_checkA.out, plans/ev14_checkB.out -->

## User said
**Answer:** You said four things: you wanted to see the pet live, and after seeing it you named three problems.

- About the seated pose, you said "Looks good, I want to see it live now".
- Four pictures of the running pet were taken, but they drew the pet's block characters as empty boxes, so they were not shown to you. <!-- plans/phone/02-ev14-live-1..4.png 780x1440, installed ~/.cargo/bin/terminal-pet built 2026-12-12 01:41 ET, tmux session ev-capy-855cb44f killed -->
- After seeing the pet live, you said "Capybara visiting doesn't look right".
- You also said "Capybara animations feel unnatural and stilted even though the still frames look good".
- You also said "Also, some of the breeds have no eyes on them for some reason".
