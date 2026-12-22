# Eval — 2026-12-09 — Capybara round 11
Verdict: replan
phone path

**Answer:** The work goes back to the planner, because you said none of the frames look like a capybara even though all three judges passed them.

## Fix next
**Answer:** Three things fail, and the first is that the walk does not look like a capybara to you.

1. The eight walk frames do not look like a capybara to you, although every judge called them one.
2. The seven roll frames do not look like a capybara to you either.
3. The seated, graze, stretch, lie-down, get-up, sit-up, nap and wade frames also fail for you.
4. The judge panel passed a round that you rejected, so it cannot be the gate that decides when the work is done.

## Criteria
**Answer:** Four of seven criteria pass, and the ones that fail are the three you judged by eye.

- [ ] You saw the eight walk frames and said "None of the frames look right. It doesn’t look like a capybara to me". <!-- FAIL Done 1 / R1-R4 (and the Ask); plans/phone/ev26-01-walk.png 780x1688; measure: largest difference 0.83 cells, 8 walk and 7 roll frames -->
- [ ] You saw the seven roll frames and said "See previous". <!-- FAIL Done 1 roll; plans/phone/ev26-02-roll.png 780x1688 -->
- [ ] You saw the seated pose and the other idle poses and said "See previous". <!-- FAIL Done 3 / R8-R10; plans/phone/ev26-03-poses-p1..p6.png 780x1310, 780x1394, 780x1230, 780x1338, 780x1530, 780x998 -->
- [x] The last judge round has three judges who each said capybara at all three steps, with every code echoed, and the judge prompt never names the animal. <!-- PASS Done 2 / R11-R15; plans/r11/round-3/judge-*/reply-1-step*.txt; grep -ci capybara scripts/capy_panel_prompt.txt = 0 -->
- [x] There is one commit for each of the three logged rounds, and no relaunch is waiting. <!-- PASS R16-R17; 658d971, 05007ff, 047e6e3 -->
- [x] The reference folder holds the nine Plate 746 frames and the three lying photos, and the reference sheet exists. <!-- PASS R5-R7; plans/r8/ref, plans/stills/capy-r11-reference.png 3300x1284 -->
- [x] The installed program matches the build, the strips are newer than the passing commit, and tests, clippy and fmt are clean. <!-- PASS Done 4 / R18-R19; cmp same; strips 16:26 ET vs commit 16:25 ET; 144 passed, clippy clean, fmt-clean -->

## User said
**Answer:** You said one thing during the eval: the capybara still does not look like a capybara.

- About the walk frames, you said "None of the frames look right. It doesn’t look like a capybara to me".
- About the roll frames and the other poses, you said "See previous".
