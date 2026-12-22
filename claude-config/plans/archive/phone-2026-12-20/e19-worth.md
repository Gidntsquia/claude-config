1. **The 30 seconds has little room.** The version just before this one took 30.4 s once. With the two optional code checkers (shellcheck and ruff) installed, the worker measured 37 to 39 s. Neither is on this computer, and being slow never fails a run.
2. **"PASS 72 tests" on GitHub counts skipped tests too.** Windows skipped 31 of the 72, many because it has no tmux or the test is for a Mac. Linux skipped 12, the Mac 4.
3. **One browser picture test wastes 12 to 14 s on GitHub's Linux and Docker machines.** It tries, finds no browser tool, and skips. Only the Mac really runs it there.
4. **The cut gives up detail.** Most features keep one real call each. The biggest loss is run-agent: 173 tests went, so its window layouts and time spellings are no longer tested.
5. **Two lines wait for you to paste into** `agents/worker.md`. Until then the worker is still told to unit-test what it builds. The text is at the end of `plans/WORKER_NOTES.md`.
6. **Small leftovers:** the trial branches named `loop/...` are still on this computer, and 32 minor code-checker remarks sit in the guard's folder, which only you may change.
