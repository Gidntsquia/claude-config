- **Worker's edits:** the guard and the worker's instructions were changed and committed. Later that evening the old guard still stopped 9 of its other commands, mostly reads and notes.
- **Guard in use now:** a separate copy of the old one. The new rules are not on for any worker yet.
- **To switch it on:** one line replaces the copy with a link to the new guard. If you say "Ship it", I run that line after the push:

`rm -rf ~/.claude/hooks/usage-guard && ln -s ~/files/claude-config/hooks/usage-guard ~/.claude/hooks/usage-guard && ./install.sh --check`
