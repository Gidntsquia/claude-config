# Left for you to do: two items from the test-suite plan that only the user runs
Answers: which two leftovers of the 2026-12-18 test-suite plan the user still has to do himself, with their tested commands, for the evaluator's reminder card.

For the evaluator: one card titled "Left for you to do", shown after the verdict is carried out; run none of it. Before drawing it, look that the three files and each line a `sed` below changes are still there, and correct the card where the cleanup changed one. For the worker: no work here; test/quick/, test/machine/ and the three files in them stay where they are.

Both tried 2026-12-19, 1:20 PM ET: the first on a scratch copy, the second in a scratch clone (`test/run` ended PASS). Line numbers are of commit 2582952.

## 1. Reword two places in `agents/worker.md` (matters: sessions cannot edit that file)

It still tells the worker to unit-test every behaviour and to run slow test files that no longer exist.

    cd ~/files/claude-config
    sed -i 's/^behavior, unit-test it, and note the criterion/behavior and note the criterion/' agents/worker.md
    sed -i -e "s/Before each push run the project's change tests and every changed\$/Before each push run the project's tests./" -e '/^  slow test file alone\.$/d' agents/worker.md
    git diff agents/worker.md     # two places: line 87 and lines 119-120

## 2. Move three test files out of the old folders (optional tidying; they run fine where they are)

    cd ~/files/claude-config
    git mv test/quick/hooks-missing.bats test/quick/statusline.bats test/machine/usage-guard-cases.bats test/
    sed -i 's|^load \.\./helpers/common|load helpers/common|' test/hooks-missing.bats test/statusline.bats test/usage-guard-cases.bats
    sed -i 's|test/machine/usage-guard-cases|test/usage-guard-cases|' test/run AGENTS.md test/helpers/common.bash
    test/run                      # ends PASS; then commit

Comments in AGENTS.md:10, test/fixtures/mcp-stub/mcp/__init__.py:2, test/fixtures/usage-guard/suite.sh:8 and test/usage-guard-cases.bats:2, :4 will still name the two old folders.
