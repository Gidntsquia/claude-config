# Eval — 2026-12-12 — Capybara live motion, eyes on every look, visit on current builds
Verdict: rerun worker
phone path

**Answer:** The work goes back to the worker, because you saw the capybara pass through itself when it gets up from sitting or lying.

## Fix next
**Answer:** One thing must be fixed first: the sit-to-walk and sit-up changes look like the body passes through itself.

1. When the capybara gets up from sitting to walk, and when it sits up from lying, part of its body seems to pass through another part in the in-between frames.
2. The pose check still prints 38 posture failures, all on the seated pose and its in-between frames.

## Criteria
**Answer:** 4 of 6 criteria pass; the pose changes and the pose check fail.

- [x] I showed you the walk recorded live, frame by frame, and you said "Feet and animations are better." <!-- PASS Done 1 / R1-R3; plans/phone/01-walk-p1.png 780x1688, plans/phone/01-walk-p2.png 780x762; from plans/stills/capy-motion-walk.png -->
- [ ] I showed you the sit-up from lying, frame by frame, and you said "See previous", meaning the body seems to pass through itself; the pose check also prints 38 posture failures. <!-- FAIL Done 2 / R4-R8; plans/phone/02-situp.png 780x1688; capy_parts.py measure rc=0, 38 FAIL lines, all posture, in plans/ev-motion-measure.log -->
- [x] The full test run passed 150 tests, the four motion tests among them, and ten motion sheets were recorded after the last code change. <!-- PASS Done 3 / R9-R10; scripts/check.sh rc=0, plans/ev-motion-check.log; capy-motion-*.png 11:36-11:37 AM ET, src commit 20683d0 11:35 AM ET -->
- [x] The eye test passed, and I showed you tan, grey, dark and snowy capybaras; you said "Works". <!-- PASS Done 4 / R11-R14; every_look_shows_an_open_eye_at_every_size_in_every_awake_pose ok; plans/phone/03-eyes.png 780x1688 -->
- [x] I showed you a capybara visiting the cat and the dog on the new build beside the judged seated capybara, and you said "Works" to each. <!-- PASS Done 5 / R15; WORKER_NOTES lists dog 3513, cat 4596, squid 5985, capybara 513311; plans/phone/04-visit-cat.png 780x1688, plans/phone/05-visit-dog.png 780x1688 -->
- [x] The squid matches its old build and only capybara code and the breed name lookup changed. <!-- PASS R8/constraints; art::golden::solo_seed_matches_old_build ok; git diff --stat b99860c..HEAD -- src: capybara.rs, capybara_art.rs, capybara_frames.rs, pet.rs -->

## Amended
**Answer:** One amendment was added to the plan this round.

- Getting up from sitting or lying must show no part of the capybara passing through another, and the worker says what caused it.

## User said
**Answer:** You said two things during the eval.

- About the walk, you said "Feet and animations are better. But, the transition from sitting to walking looks weird—it feels like part of the capybara is phasing through itself. Investigate."
- About the sit-up, you said "See previous".
