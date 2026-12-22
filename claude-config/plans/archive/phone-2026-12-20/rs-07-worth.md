1. **The end-to-end test with real Claudes was not repeated here.** Today this project has used 29 of its 30 launches, and each step of that test uses 2. The worker reports it passed at about 2 PM. Matters: checks 1 to 5 rest on the worker's word, the restore test, which uses stand-ins, and my replay.
2. **The final judge is your next real restart.** The plan asks you to say whether all five held after you run `/restore-sessions` for real.
3. **A session counts as open if its history was written in the last minute before the stop.** A clean shutdown deletes the file the plan relied on, so the worker added this rule. The cost: a session you closed without `/exit` in the minute before a restart comes back too.
4. **The "Resume from summary" menu has not been seen with a real Claude since Dec 12.** The handling is built and tested on a drawn copy only.
5. **A session that works by itself for over a minute is marked "mid-task, not continued"** even though it is working. This only affects the wording of its line.
6. **Not pushed, so CI has not run it on the Mac or Windows.**
7. **Leftover test sessions.** The worker's older test folder `~/.cache/claude-config-cleanup/e2e` still has sessions in it. They are only counted, not offered, but they add to the "others" number.
