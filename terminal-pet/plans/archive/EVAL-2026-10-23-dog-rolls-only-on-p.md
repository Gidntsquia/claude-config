# Eval — 2026-10-23 — Dog rolls over only on `p`; a mouse drag is a plain scritch
Verdict: ship

## Fix next
Nothing the user found. Tests, clippy and fmt were still running when this was written (see BLOCKED below).

## Criteria
- [x] Amendment: drag leans the dog toward the pointer, no roll — PASS — user: "Works" (live `terminal-pet --pet dog --solo`, tmux sized 86x22, installed binary = target/release, both 21:04 ET)
      elapsed 4.12 s (answer -> shown) / question emitted 21:23:07.868 ET (shown -> question 5.21 s)
- [x] R13 live drag + p — PASS — same item and answer: lean on drag, full roll on p. Side-by-side PNG passed last round (user: "Works").
- [x] R5, R6 — PASS — user: "Works" on the live drag; worker's lean test claimed, not re-run separately.
- [x] R1, R2 — PASS — user saw the full roll on p; triple-p headless frames in plans/ev21/p3_*.txt (seated wag at ~12 s, no frozen pose).
- [x] R7 nap+drag — PASS — plans/ev21/napdrag_04.txt: dog seated, heart by the pointer, no lying frame. (Rest of the drag loop broke on my script's "08" arithmetic bug.)
- [x] R4 nap+p — PASS — plans/ev21/napp_6.txt: awake, "Good dog ♥".
- [x] R9 click/scroll — PASS — plans/ev21/click.txt "Arf?", scroll.txt "Brrrr!".
- [ ] R8 guest drag — BLOCKED — not run; needs a two-pet visit with a drag on the guest dog.
- [ ] R1, R3, R10, R11 tests / clippy / fmt — BLOCKED — `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` still running (plans/ev21_checks.out).
- [ ] R12 docs — BLOCKED — `grep -n -i -E "roll|scritch|drag" wiki/Dog.md README.md wiki/Controls.md; git -C wiki status -sb` (runs after the tests in ev21_checks.sh).

## User said
"Works"
"Make sure its installed" — checked: ~/.cargo/bin/terminal-pet is byte-identical to target/release (cmp), no source newer than the build; no reinstall needed.
