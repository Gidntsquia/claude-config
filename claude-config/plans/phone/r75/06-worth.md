1. **Three test files are still slow on their own.** The plan wanted each under 1 s; two are not: restore-sessions 2.2 s, report-writer 1.2 s (helper 0.9 s is fine). They only run when you touch those features. The worker says the scripts being tested must start fewer programs to get faster.
2. **The "three runs" are one run started three times**, not three separate runs. Same commit, all five jobs passed each time. Starting new runs would also start 20 extra repeat jobs.
3. **On a pull request the Mac tests are now two steps of up to 20 min each**, where they were one of 20; a stuck run can take longer to fail.
4. **The kept-Firefox speedup has never run on a real Mac here** (no Mac on this machine); it passed in GitHub's Mac job.
5. **A leftover file in your folder:** hooks/usage-guard/test.sh.bak is not saved in git. Not part of this work.
