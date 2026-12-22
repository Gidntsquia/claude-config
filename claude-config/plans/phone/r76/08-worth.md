1. Four saved changes to the wiki were never pushed, so the public help pages are out of date. One is from this work, the other three are earlier evaluator updates. "Ship it" would push them.
2. A test that uses Maven (a Java build tool) failed once on Ubuntu. The worker took it for a failed download, without proof, and now lets the download try three times. You ruled out retries for flaky tests earlier, so you may want a say. It passed in both runs since.
3. Run alone, the restore-sessions tests take 2.6 seconds and the report-writer tests 1.5. The plan wanted each under 1.
4. The fast local run leaves slower tests to GitHub. After a run-agent edit it skips 169 of them, so a mistake there can show up only after a push. The plan asks for this.
5. The three green runs of pull request 8 are one run started three times, not three separate runs.
6. A pull request's Mac tests are now two steps of up to 20 minutes each, so a stuck run can take longer to fail.
7. A leftover file, `test.sh.bak` in the usage guard's folder, is not part of this work. It does no harm.
