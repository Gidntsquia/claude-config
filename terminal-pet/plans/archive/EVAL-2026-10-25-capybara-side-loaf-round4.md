# Eval — 2026-10-25 — a chill resting-loaf capybara in side view (capybara round 4)
Verdict: replan
phone path

## Fix next
- The side-view loaf does not look like a capybara to the user, in either version (default 31x12 or `CAPY_LOAF=long`): "This stinks", "even worse… redo it". See plans/phone/01-default-loaf.png, 02-long-loaf.png.
- The user does not want more pictures of this design: "Stop sending me these. I don't like them".

## Criteria
- [ ] Ask ("It needs to look like a chill capybara", judged next to a photo) — FAIL — plans/phone/01-default-loaf.png 780x1688; user: "This stinks. It doesn't look good at all"
- [ ] R1 loaf shape — FAIL — 01 (default) and plans/phone/02-long-loaf.png 780x1688 (long); user: "It's even worse. I don't like it, redo it"
- [ ] R2 head box / nose / chin — FAIL — same picture as R1 (01); user rejected the whole drawing
- [ ] R3 eye and ear — FAIL — same picture (01); user rejected the whole drawing
- [ ] R4 block cells only, every pose — FAIL — poses not built yet (worker stopped per R10)
- [ ] R5 colours / underside band — FAIL — same picture (01); user rejected the whole drawing. Colour tables: no `Rgb(` lines changed in `git diff 20e5261 HEAD -- src/capybara.rs`
- [ ] R7 slow blink — FAIL — plans/phone/03-blink.png 896x1688 (eye frames A/B from a live 96x22 run, eye cell at row 6 col 65 is `▄` then `█`); user: "Stop sending me these. I don't like them"
- [x] R10 order of work — PASS — WORKER_NOTES record the still, the photo URL (commons Sleeping_Capybara.jpg) and the stop before poses
- [ ] R11 carried over / docs re-rendered — FAIL — docs/wiki not re-rendered (waiting on approval that did not come)
- [ ] R6, R7-8 counts, R9, R11-12 tests — BLOCKED — `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` (plans/eval-checks.log) still running when this was written
- [ ] R12 installed binary — FAIL — ~/.cargo/bin/terminal-pet (Oct 24 17:05 ET) older than target/release (Oct 24 21:17 ET); worker had not run `cargo install` yet

## User said
- On 01-default-loaf.png: "This stinks. It doesn't look good at all"
- On 02-long-loaf.png: "It's even worse. I don't like it, redo it"
- On 03-blink.png: "Stop sending me these. I don't like them"
