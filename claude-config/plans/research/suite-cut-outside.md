# How others cut a bloated test suite, and how comparable repos test (2026-12-18)

Answers: how many tests and CI minutes comparable dotfile and shell-tool repos have, techniques for shrinking a test suite and their evidence, risks of deleting tests, keep-or-delete rules two people apply the same way, time and test-to-code rules of thumb.

Researcher, 9:37–9:38 PM ET.

## Comparable repos

- Tests (shallow clones): rbenv 179 bats; asdf 360 bats + 94 Go; tfenv 17 shell scripts; nvm 636 urchin files; yadm 119 pytest; ohmyzsh 14; thoughtbot/dotfiles, holman/dotfiles, mathiasbynens/dotfiles none.
- CI minutes (GitHub API): rbenv 0.2 ubuntu, 0.6 macos (run 48076058792); tfenv 2.0 and 3.1 (28536018163); ohmyzsh installer 0.3 each (49755162238); asdf median 3.1; nvm 10 to 20. None runs Windows or WSL except nvm's `windows-nvm.yml`.
- This repo: 795 tests; macOS 9.6 min, ubuntu 5.5, wsl 6.2, windows 4.3: 2 to 4 times rbenv's or asdf's tests and over 10 times their CI minutes.
- Unverified: yadm's CI minutes (`gh api repos/yadm-dev/yadm/actions/workflows/test.yml/runs?per_page=1&status=success` gave no id); chezmoi not probed.

## Techniques and their evidence

- Coverage-based minimization: mixed. Rothermel et al. (ICSM 1998): "can severely compromise" fault detection. https://bibtex.github.io/ICSM-1998-RothermelHOH.html
- Killed-mutant reduction: Shi et al. (FSE 2014), 18 projects: the reduced suite kept every killed mutant. https://mir.cs.illinois.edu/gyori/pubs/fse14reduction.pdf
- Predictive selection (Facebook 2019): a third of tests, over 99.9% of faulty changes caught; needs a large history. https://arxiv.org/pdf/1810.05286.pdf
- Dodds: "Write tests. Not too many. Mostly integration." https://kentcdodds.com/blog/write-tests
- Beck: keep one system-level test and "delete the other, now redundant, system-level tests"; "the fewest possible system-level tests to give me the desired confidence." https://newsletter.kentbeck.com/p/additional-testing-after-refactoring
- Arko (2025): delete a test whenever it lowers confidence in a change (flaky, skipped, forcing many edits, old requirements). https://andre.arko.net/2025/06/30/you-should-delete-tests/
- Google: about 1.5% of test runs flaky. https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html
- Unverified: "delete tests that never failed" as a studied technique; no source found.

## Risks of deleting, and bounds

- A reduced suite can lose fault detection (Rothermel), and holds up less as code changes (Shi).
- Bounds: count faults caught before and after; one system-level test per behaviour (Beck); a slower second stage run less often, and a bug found there gets a fast test (Fowler, https://martinfowler.com/articles/continuousIntegration.html); delete flaky and skipped tests first (Arko); this repo's own `escape:<id>` tests tied to a past bug.

## Rules of thumb

- Fowler: a ten-minute build; a second stage may take hours. DORA: a few minutes, 10 at most. No published per-change figure was found.
- Test-to-code: no official rule; Rails apps average 1.03 test lines per code line, half at 0.67 or lower. https://semaphoreci.com/?p=296

## Approaches ranked for this repo

1. Fault-catch reduction: reuses `bin/release/faults` and `test/results/fault-catches.txt`.
2. Fold end-to-end tests of one feature into one per behaviour (Beck).
3. Slow real-tool tests to release-only (cuts waits, not counts).
4. Delete flaky, skipped and empty tests.
5. Coverage minimization (no bash coverage tool).
6. Predictive selection (no history at that scale).

Limit on 1: the patches were written by the tests' author, so the cut keeps only what they model; a feature without patches needs a smoke test. Recommended: 1 + 3 with one smoke test per feature.

## Keep-or-delete rules

- Set cover: while a fault is caught by some test but by no kept test, keep the fastest test that catches the most such faults; add one fastest test per feature with no patch, one install smoke test per OS, and every `escape:<id>` test. Keeps fewest; loses what patches do not model (Windows path forms, timing races).
- The repo's own rule: keep a test that catches any planted fault, carries `escape:` or `standin:`, or is its feature's last. Cuts less.
- Per-feature cap: N fastest tests per feature inside a seconds budget. Predictable; N is arbitrary.

Recommended: set cover with the `escape:` clause, checked by `bin/release/faults` printing the same `caught <n> of <m>` before and after.

## Earlier practices that apply

- A test is worth keeping when a planted fault turns it red, or it is `escape:`/`standin:`: `plans/research/ci-red-fix-or-replace.md`, "How this repo decides a test is worth keeping".
- The suite grew from 0 to 503 tests in one day's port: `plans/research/test-speed.md`, "Where it went wrong" item 1.
- List what removing each check loses before removing it: `/home/jaxon/files/terminal-pet/plans/research/check-speed.md`, "What each slow test alone catches".
- A check runs often only if its result can change a decision: `/home/jaxon/files/deadlock-street-brawl-mod/plans/research/check-information-per-minute.md`, "Where each existing check belongs".
- Done-checks in plans caused full runs on every change: `/home/jaxon/files/deadlock-street-brawl-mod/plans/research/yardstick-quick.md`, "Who reads the yardstick".
