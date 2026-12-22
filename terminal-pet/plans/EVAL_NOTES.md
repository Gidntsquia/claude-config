# Eval notes

How the user wants evals run in this repo. The evaluator reads this first and adds a line when the user states a lasting preference.

## User runs plain `terminal-pet` from ~/.cargo/bin, which can be an older build than target/release during evals

The user tests by typing `squid-pet` (the copy in ~/.cargo/bin), not `./target/release/squid-pet`. Workers don't always re-run `cargo install`, so that copy can be older than the code being evaluated (it happened on 2026-10-04: `--color` showed as an unknown argument).

**Why:** the user hit an "unknown argument" error during the eval and asked for the installed copy to be updated.
**How to apply:** before handing the user commands to try, compare the dates of ~/.cargo/bin/squid-pet and target/release; if the installed one is older, offer `cargo install --path .` first.
- Judge how the dog looks (legs, profile) live in a running terminal, not only from stills; the user said stills look off.
- Timed states (e.g. the dog nap) are triggered on demand for the user to watch; never ask them to wait for a random timer (user: "Start it for me, it's taking too long").
- Capybara too (2026-12-12, phone eval): the user wants to see the pet live, not only stills ("Looks good, I want to see it live now"); phone-shot tmux draws the sextant blocks as empty boxes, so show it live on the desktop path. Live, the user then said "Capybara animations feel unnatural and stilted even though the still frames look good": judge capybara motion running, never from stills alone.
