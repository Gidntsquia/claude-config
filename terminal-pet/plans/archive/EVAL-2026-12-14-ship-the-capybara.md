# Eval — 2026-12-14 — Ship the capybara, remove the shape check and the slow tests
Verdict: ship
<!-- no-flash: PASS (1 window(s) hidden before first paint, max exposure 0 ms, 373 zlog samples over 37.2 s, 1 run window(s) never on-screen before their show) -->

**Answer:** The work ships, because all five criteria pass and you said the live capybara works.

## Fix next
**Answer:** Nothing needs fixing.

## Criteria
**Answer:** All five criteria pass.

- [x] The installed pet ran live as a capybara in a window beside this terminal, and you said "Works" when asked whether it was the capybara you wanted. <!-- PASS Done 1 / R1, R3 and the Ask; installed binary 2026-12-14 13:13:46 ET, newer than 90782e6 and a6f9ed0; picture ~/.claude/local-tools/evshow.state/4ff5032c-e7f2-478a-bb2a-2bdc44ea8b2d/shown.png 2560x1440; hidden: 2623530 328 328 capy-ev-b6d6df (create 328 328); shown: 2623530 capy-ev-b6d6df 1030 0 1530 1400; elapsed 2.55 s (answer -> shown); question emitted 13:28:23.649 ET (shown -> question 2.71 s) -->
- [x] GitHub holds the approved capybara, because the first push went through and later pushes built on it. <!-- PASS Done 1 / R2; worker: push 7e74589..90782e6 accepted; ls-remote now a6f9ed0, a descendant of 90782e6 -->
- [x] The removed shape check now only says it was removed, no script calls it, and the capybara drawings are unchanged. <!-- PASS Done 2 / R4-R5; "measure was removed" rc 2; grep finds only the stub branch and comments; git diff 90782e6 -- src/capybara_frames.rs empty; plans/ev-ship-checks.log -->
- [x] The full check run passed in 2.2 seconds, with 104 tests left and the three capybara picture tools and the squid test still there. <!-- PASS Done 3 / R6-R9; check.sh: rc 0 in 2.2 s; cargo test -- --list 104; dump_rig, dump_panel, dump_frames, golden present; plans/ev-ship-list.txt -->
- [x] GitHub and the installed pet both hold the final commit. <!-- PASS Done 4 / R10; ls-remote a6f9ed0 = rev-parse main; installed 13:13:46 ET after commit 13:13:21 ET -->

## User said
**Answer:** You said one thing during the eval.

- About the live capybara, you said "Works".
