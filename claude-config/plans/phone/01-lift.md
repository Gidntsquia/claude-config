- **This round's worker:** changed the guard and committed it. The old guard still stopped 2 of its other commands tonight: one search and one note.
- **Guard in use now:** still the copy of the old one, so no worker has the new rules yet.
- **To switch it on:** one line. If you say "Ship it", I run it after the push:

`rm -rf ~/.claude/hooks/usage-guard && ln -s ~/files/claude-config/hooks/usage-guard ~/.claude/hooks/usage-guard && ./install.sh --check`
