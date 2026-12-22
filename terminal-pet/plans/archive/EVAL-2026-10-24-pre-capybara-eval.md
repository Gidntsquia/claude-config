# Eval — 2026-10-24 — A capybara pet on a riverbank with a hot spring
Verdict: rerun worker

## Fix next
1. No capybara work exists. `./target/release/terminal-pet --pet capybara --solo` prints "unknown pet 'capybara' (choose from: squid, cat, dog)". There is no `src/capybara.rs`, no `src/capybara_art.rs`, and `grep -i capy src README.md` finds nothing. HEAD is still eb43f74 (dog lean), the tree is clean, and WORKER_NOTES.md (last written Oct 23 21:05) has no capybara section.
2. Nothing was put in front of the user. There was no capybara to open, so no (user) criterion could be judged. All of them are listed below as not yet judged.

## Criteria
- [ ] R1 — FAIL — `--pet capybara` gives "unknown pet"; `--help` lists only squid|cat|dog.
- [ ] R2-4 — FAIL — no capybara scene to capture (not yet judged by user).
- [ ] R5-8 — FAIL — no capybara idles (not yet judged by user).
- [ ] R9-13 — FAIL — no capybara keys or mouse handling (not yet judged by user).
- [ ] R14 — FAIL — no capybara variants (not yet judged by user).
- [ ] R15-17 — FAIL — `grep -i capy src` is empty, so there is no `Msg::Splash`/`SPL`/`ARRC` (not yet judged by user).
- [ ] R18 — FAIL — no capybara guest.
- [ ] R19-20 — FAIL — not run; the squid and cat code is unchanged since the last ship, but the capybara tests and install required here don't exist.
- [ ] R21 — FAIL — `wiki/Capybara.md` and `docs/capybara-pet.png` are missing.
- [ ] R22 — FAIL — not yet judged by user; WORKER_NOTES has no capybara "Show first" section.

No evshow history: nothing was opened, so there are no elapsed or shown -> question lines.

## User said
(nothing; the eval stopped before any question)
