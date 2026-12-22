# Tests written by coding agents, shell-tool test practice, and which test machinery a small repo needs (2026-12-18)

Answers: why coding agents grow test suites and which instruction lines stop it, whether to keep a custom bats runner, cache, fault patches and repeat jobs, cheapest cross-OS checks per CI job, what shellcheck and ruff catch and miss.

Researcher, 9:47–9:49 PM ET.

## Anthropic's guidance

- Give Claude a check to run: "the single most useful line in your CLAUDE.md is the command that runs it". For a bug: "write a failing test that reproduces it, then fix it". On reviews: "If you fix every finding, you end up with extra abstraction layers and tests for cases that can't happen." A rule with no exceptions belongs in a hook, not CLAUDE.md. https://code.claude.com/docs/en/best-practices
- "Tests are there to verify correctness, not to define the solution"; "if any of the tests are incorrect, please inform me rather than working around them". https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

## Reports on agent-written tests

- Pinto, "Do AI-Generated Tests Verify Anything?" (arXiv 2612.22284), 8 industrial repos built with agents: up to 30% of assertions only check a value is present; files with full line coverage kill zero mutants. https://arxiv.org/abs/2612.22284
- Beck, "Augmented Coding": a warning sign is "the genie was cheating, for example by disabling or deleting tests"; "Write just enough code to make the test pass - no more". https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes
- Google's mutation testing runs per change at review, not as standing upkeep; 85% of mutants were first rated unproductive. https://arxiv.org/pdf/2102.11378
- Unverified: measured data from GitClear, Ronacher, Hashimoto, Huntley; studies of agents weakening tests.

## Instruction lines found in real repos and posts

- wolfi-dev/os: "When adding tests, always review existing tests and avoid creating redundant tests."
- dasch-swiss/dsp-api: "Add tests only within the scope of the task."
- ithacaxyz/account: "Don't write redundant tests: If something is already sufficiently tested, don't duplicate".
- MatterHackers/agg-sharp: "Tests should run as fast as possible—fast tests get run more often".
- scratchfoundation/scratch-www: "When fixing a bug, start by adding one or more failing tests that reproduce it".
- Kiran: "Budget: at most 10 new tests per change. Need more? Ask first, with a reason." "Every new test must fail without the fix and pass with it." "No test that only checks a mock was called." https://dev.to/honeykiran/your-agent-wrote-1800-tests-almost-none-of-them-matter-2487
- origo: "Before writing a new test, you MUST search the tests/ directory". https://origo.prose.sh/high-coverage-zero-signal

## Why agents grow suites

Adding a test block is lower-risk than editing one; the agent misses tests elsewhere that cover the path; count is visible and value is not; a reviewer asked for problems yields tests for cases that cannot happen; standing rules ask for a test per fix (here `.claude/CLAUDE.md` "Add the test first").

Lines that curb growth: fail-first for every new test; search and extend before adding; tests only within the task's scope; a per-change cap; no test that only checks a stand-in was called; deleting a test needs a stated reason.

## Shell and Python practice

- bats-core `--jobs` "requires GNU parallel or shenwei356/rush"; `--filter-tags` picks by tag. https://bats-core.readthedocs.io/en/stable/usage.html
- bats-core's own CI: Ubuntu, Windows, macOS, shellcheck as its own job, and bash 3.2 to 5 on Linux in the `bash:<version>` Docker images, so bash 3.2 is checkable without a Mac. No WSL job.
- ShellCheck catches quoting, misused commands, robustness, shebang-based portability, carriage returns; it has no bash-version target. https://github.com/koalaman/shellcheck/blob/master/README.md
- ruff PLW1514 flags `open()` without `encoding=` (the cp1252 trap); preview-only. https://docs.astral.sh/ruff/rules/unspecified-encoding/
- This repo runs no shellcheck, ruff, pyright or shfmt; 86 shell files, 60 Python files, 120 `.bats` files tracked.
- Fowler on flaky tests: quarantine and fix or "throw a non-deterministic test away"; no scheduled repeat jobs. https://martinfowler.com/articles/nonDeterminism.html
- The repo is public: standard runners cost nothing.
- Small CLI install workflows run install plus one smoke command per OS (Stencila, Entroping, upsun/cli).
- Unverified: any other project keeping its own bats replacement; who keeps fault patches in small projects; pyright's value here.

## The machinery: three packages

No outside source keeps any of it at this size. Once the whole suite runs in 30 s, the cache, the change picker, tiers, core/heavy marks and the budget file lose their reason; fastbats saves seconds only while there are hundreds of tests; pyhost matters only while hundreds of tests start python.

1. Plain bats + static checks: a `test/run` of about 100 lines runs shellcheck, ruff, `bash -n`, then bats and pytest. fastbats, pyhost, cache, picker, tiers, budget, repeat jobs, trust report, faults and their 104 tests go. Gives up the planted-fault count and flakiness statistics.
2. Package 1, with `bin/release/faults` kept as a by-hand script and patches only for kept tests. Keeps proof a cut kept its catches; costs patch upkeep.
3. Today's runner trimmed: fastbats, pyhost and repeat jobs go; tiers, picker and cache stay. Misses "nothing left out".

Ranked against the user's goals: 1, 2, 3. Recommended: 1, after one last faults run that checks the cut.

## Cheapest cross-OS checks per job

- Ubuntu: shellcheck, ruff, `bash -n`, the whole suite, and the shell tools under the `bash:3.2` Docker image.
- macOS (`macos-15`): `./install.sh` into a scratch HOME, `--check`, one smoke call per tool family.
- Windows Git Bash: install, `--check`, smoke calls that pass a path and print UTF-8.
- WSL: setup-wsl (about 53 s), install, `--check`, opener smoke calls.
- Docker: clean-image install and `--check`.

## What static checks catch and miss

- Catch: unquoted expansions, CRLF in scripts, missing `|| exit` after `cd`, parse errors, undefined names, `open()` without encoding, files named in docs that do not exist.
- Miss: bash-4 features that fail only when run under 3.2 (`declare -A`, `${x,,}`, `mapfile`), GNU vs BSD flags, MSYS path rewriting, `C:/` forms, cp1252 output, ignored `TZ`, races, wrong but valid behaviour. Those need the per-OS smoke runs.
