# Eval — 2026-12-20 — Clean this repo's code, and make the cleanup a skill
Verdict: ship

**Answer:** The work is shipped, because you said so, and your own run of the cleanup skill afterwards showed the last check working.

## Fix next
**Answer:** Nothing needs fixing.

## Criteria
**Answer:** All five of the plan's checks pass, the last one on your own project and not on the trial folder.

- [x] New sessions found every planted fault in all ten parts, and each finding is fixed or left with a reason. <!-- PASS done 1: R3 R4 R9 R11 R12; three parts needed a second read; ten audit places read on 80ffd1b; plans/phone/e20-01-read-p1.png 780x1480 -->
- [x] The one-page tour has the seven things the plan asks for. <!-- PASS done 2: R1 R2 R13; plans/phone/e20-02-tour-p1.png to -p8.png, 780x1590 -->
- [x] The old and new programs gave the same answer to six of seven inputs, and the seventh was a crash that is now fixed. <!-- PASS done 3: R6 R7 R8 R10; CI run 50586846126 "PASS 72 tests"; the old suite's comparison is the worker's, plans/cleanup/; plans/phone/e20-03-same.png 780x1260 -->
- [x] All 12 pieces landed in the planned order with their five test jobs green, and they are installed. <!-- PASS done 4: R1 R5; PRs 22 to 33; plans/phone/e20-04-parts.png 780x1468 -->
- [x] You typed the cleanup skill in the planner in your Deadlock mod, and it asked one round of questions after about 8 minutes and wrote a plan from that project's own faults about 2 and a half minutes after that. <!-- PASS done 5: R14-R18; typed 1:04:13 PM ET, question 1:12:05, PLAN.md 1:14:42; session cfe5fa39. The run on the six planted faults in ~/files/llc-advisor-cleanup-trial was not made by the planner, only the worker's audit -->

## Worth a look
**Answer:** Eight other things stood out, the long build and the longer code most.

1. The work took about 10 and a half hours, and you had said that taking far too long would make you distrust the result.
2. The code grew from 25,183 lines to 34,198, while the largest file fell from 3,797 lines to 526.
3. Nobody ran the Mac window tools on a real Mac, the weekly roundup's container test, the release rehearsal with a Mac's keychain, or a window on a monitor left of the first one.
4. The restore check can report a false failure, which happened in one of the worker's four real runs. <!-- verify.sh; probably Claude's grey suggestion, not confirmed -->
5. The two leftover chores are done and pushed, and all five test jobs on GitHub are green. <!-- d977630, 4238bb8; CI run 50661913320 -->
6. The worker left 14 working copies of 147 MB in a cache folder, with their branches. <!-- ~/.cache/claude-config-cleanup -->
7. The full test run takes 3 to 5 seconds longer by the worker's measure, because it checks the code's format too.
8. One comment in a test file still names a deleted page, which is tiny. <!-- test/usage-guard-cases.bats:2 -->

## User said
**Answer:** You said four things during the eval, and the last one starts a new plan.

- About what happens next, you said "Ship it".
- About the leftover chores, you said "Give me the commands I need for my things so I can run them on my computer with copy +paste".
- About running them, you said "Done on all. Check".
- About what to plan next, you said "Now I want to fix the issues with restore-sessions-- I've been annoyed with it in my own usage. I want the planner to read the session logs.".
