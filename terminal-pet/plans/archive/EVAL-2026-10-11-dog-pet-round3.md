# Eval — 2026-10-11 — Backyard dog pet + Pet trait + checklist (round 3)
Verdict: replan

## Fix next
1. Squid eye size bug the user spotted (default squid, in a ~1/3-width pane): needs investigating.
2. Dog is tiny in a 1/3-width pane next to the cat and squid (`--pet dog` in a narrow tmux pane).
3. Mid roll-over the dog looks like it is sitting down.
4. A dark shape hangs under the dog's belly between the legs (standing side view).

## Criteria
- [x] Amendment: roll-over in-between frames — PASS — user: "Smooth, but it looks weird. Like the dog is sitting down. The dog also still looks weird-- (see image). There's this weird thing hanging around." elapsed 2.49 s (answer -> shown); question emitted 14:10:36.932 ET (shown -> question 2.31 s)
- [x] Amendment: belly close to fur color in every breed — PASS — user: "Works". elapsed 1.03 s (answer -> shown); question emitted 14:12:09.810 ET (shown -> question 95.19 s; watcher failed on item 2, shown by hand after placing the terminal)
- [ ] Amendment: proportions right, dog cute next to cat/squid — FAIL — user: "Nope-- (see image). The dog is super tiny. We also found a bug with the eye size on the squid that we need to investigate". elapsed 2.05 s (answer -> shown); question emitted 14:12:21.432 ET (shown -> question 3.58 s)
- [x] The Ask (wiki Adding-a-pet page) — PASS — user: "Works". Watcher failed (elapsed 5.81 s, not shown: queue repeated item 3); page shown by hand with win.sh show, no shown -> question line in history.
- [x] R1–R14 — PASS — as round 2; not re-asked.
- [x] R6/R9 — PASS — cargo test 76 pass incl. `art::golden::solo_seed_matches_old_build`.
- [x] R8 — PASS — grep finds only social.rs:432-433 arrive mapping.
- clippy -D warnings, fmt --check: clean.
- Note: ~/.cargo/bin/terminal-pet is from Oct 9, older than target/release (Oct 11 14:02); run `cargo install --path .` before trying by hand.
- Note: watcher's fginfo read 0 0 0 0 0 0 at start, so the terminal was not placed left for item 1; fixed by hand from item 2.

## Amended
- 2026-10-11: roll-over must not read as sitting; no dark shape under the belly; dog not tiny next to cat/squid in equal panes.

## User said
- "Also move this terminal to the left again"
- "We also found a bug with the eye size on the squid that we need to investigate"
