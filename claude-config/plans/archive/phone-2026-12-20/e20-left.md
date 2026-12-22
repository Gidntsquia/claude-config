**1. Reword two places in the worker's instructions**

This one matters, because sessions cannot edit that file. It still tells the worker to unit-test every behaviour and to run slow test files that no longer exist.

```
cd ~/files/claude-config
sed -i 's/^behavior, unit-test it, and note the criterion/behavior and note the criterion/' agents/worker.md
sed -i -e "s/Before each push run the project's change tests and every changed\$/Before each push run the project's tests./" -e '/^  slow test file alone\.$/d' agents/worker.md
git diff agents/worker.md
```

The last command shows the two changed places.

**2. Move three test files out of the old folders**

This is optional tidying. They run fine where they are.

```
cd ~/files/claude-config
git mv test/quick/hooks-missing.bats test/quick/statusline.bats test/machine/usage-guard-cases.bats test/
sed -i 's|^load \.\./helpers/common|load helpers/common|' test/hooks-missing.bats test/statusline.bats test/usage-guard-cases.bats
sed -i 's|test/machine/usage-guard-cases|test/usage-guard-cases|' test/run AGENTS.md test/helpers/common.bash
uvx --from shfmt-py==4.3.0 shfmt -w -i 2 -ci -sr test/hooks-missing.bats test/statusline.bats test/usage-guard-cases.bats
test/run
```

The `uvx` line is new: the cleanup added a format check that the three files fail without it. When `test/run` ends "PASS", commit.

Both sets of commands can be copied from `plans/phone/e20-left.md`.
