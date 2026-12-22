# Which testing approach fits a small one-maintainer multi-OS tool repo: the online evidence (2026-12-18)

Answers: does test-first pay off, what finds bugs per effort, who argues for testing less and by what rule, what small dotfile and CLI projects rely on, a written policy for when to add or delete a test, what replaces deleted tests.

Researcher, 9:49 PM ET.

## Test-first: the studies

- Fucci et al. (TSE 2017), 39 professionals: "Sequencing, the order in which test and production code are written, had no important influence" on quality or productivity; short, steady cycles mattered. https://arxiv.org/abs/1611.05994
- Nagappan et al. (2008), 4 Microsoft and IBM teams, no control group: 40 to 90% lower defect density, managers estimated 15 to 35% more development time. https://doi.org/10.1007/s10664-008-9062-z
- Ghafari et al. 2020: the evidence is "contradictory and inconclusive". https://arxiv.org/abs/2007.09863
- Unverified: effect sizes of the Rafique & Mišić 2013 meta-analysis (abstract not found; doi 10.1109/TSE.2012.28).

## What finds defects

- Google, "Software Engineering at Google" ch. 14: "Unit tests alone cannot verify" compatibility with configuration or environment; "configuration changes are the number one reason for our major outages"; "Unit tests are limited by the imagination of the engineer writing them"; a defect found by exploring gets an automated test; "Probers should be used in any live system." https://abseil.io/resources/swe-book/html/ch14.html
- Yuan et al. (OSDI 2014): 58% of catastrophic failures could have been found by simple tests of error-handling code. https://www.usenix.org/conference/osdi14/technical-sessions/presentation/yuan
- Unverified (secondary source only): McConnell's table, no single technique passes about 75%, four together average 99%. https://kevin.burke.dev/kevin/the-best-ways-to-find-bugs-in-your-code/
- Wayne: "there's more evidence that code review reduces bugs, and the evidence shows a bigger effect". https://hillelwayne.com/talks/what-we-know-we-dont-know

## Positions on testing less

- Coplien: "Throw away tests that haven't failed in a year"; weight at system level. https://henrikwarne.com/2014/09/04/a-response-to-why-most-unit-testing-is-waste
- Beck: "I get paid for code that works, not for tests"; test as little as reaches the confidence wanted, carefully where mistakes tend to happen. https://stackoverflow.com/a/153565
- Bernhardt, functional core / imperative shell: unit-test the branching core; integration-test the shell or leave it. https://www.destroyallsoftware.com/talks/boundaries
- North, spike and stabilise: ship untested to learn, add tests to what survives. https://lizkeogh.com/category/spike-and-stabilize
- Hickey: tests are guard rails that "don't point your car in any particular direction".
- Fowler, "TestCoverage": enough when "You rarely get bugs that escape into production" and "You are rarely hesitant to change some code for fear it will cause production bugs". https://martinfowler.com/bliki/TestCoverage.html
- Beck's Test Desiderata: "Writable" (cheap relative to the code tested), "Predictive". https://testdesiderata.com/

## What small multi-OS projects rely on

- chezmoi: one script per command as end-to-end tests, tests skip when a tool is missing. https://chezmoi.io/developer-guide/testing
- The dotfile pattern: CI runs the real setup script on a fresh runner and asks only whether it ran to the end; it caught a renamed dependency and a syntax error. https://dev.to/mattorb/ci-your-macos-dotfiles-with-github-actions-17a8
- Unverified: maintainers of Homebrew, starship, mise, nvm, oh-my-zsh on why they test as they do (not found).

## Approaches ranked for this repo

1. A real install smoke test on each CI OS: install into a scratch HOME, `install.sh --check`, call each shipped tool once. Aims at the bugs that happened (portability, environment).
2. Static checks: shellcheck, a Python linter, bash 3.2 parsing.
3. Regression tests only for bugs that reached a real machine.
4. Unit tests only for branching pure logic (time math, the guard's decision, parsers).
5. A full test-first pyramid: rejected, evidence inconclusive and time cost real.

Recommended: 1 + 2 + 3, with 4 where the logic branches.

## The "test first for every change" rule

Narrow it to bug fixes (reproduce, see it fail, fix) and new branching logic; drop it for prompt text, docs, config wording and test machinery. The evidence backs neither the order nor the blanket scope.

## A policy in 7 lines

1. A bug that reached a real machine gets one test that fails without its fix (Google ch. 14).
2. New code gets a test only when it holds branching logic that can run without the OS; shell glue does not (Bernhardt, Beck).
3. Every shipped tool is covered by the per-OS install smoke test, not by its own test (Google ch. 14).
4. No test asserts the wording of prompts or docs, or the test machinery itself, unless it guards a past bug (Fowler, Beck).
5. One test per behaviour; when two cover it, delete the slower (Beck).
6. Delete a test that is flaky, skipped, or needs edits for unrelated changes (Arko).
7. Delete a test that has not failed for a real reason in a set period, unless it guards a past bug (Coplien: a year).

## What replaces deleted tests

Static analysis; a real install on each OS; review (here the evaluator session); daily use. The maintainer uses the repo daily on WSL, so WSL and Linux breaks show within hours; Mac and Windows are not used daily, so CI's install smoke there stays.

Unverified: evidence that shellcheck catches real shell defects (not searched).
