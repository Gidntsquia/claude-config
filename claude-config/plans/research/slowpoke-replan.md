# Slowpoke proof run and the round page's pictures (replan of 2026-12-12)

Answers: why no Slowpoke judged-loop run was made, why the round page showed no heron picture, who can make the run in terminal-pet, usage-guard launch counts, Slowpoke reference art, terminal-pet's pets, animations, capture and guard commands.

Researched 2026-12-12, 12:41–12:44 PM ET, by three researchers (tiers repo, repo, external).

## A. The heron picture and the round page

- No heron picture was ever made. "Heron" is text only, in the recorded fixture `test/fixtures/judge-loop/two-rounds/` (`ref.txt`, `loop/anchors/ref-heron.txt`, `round-*/cand-*/out/art.txt` lines such as "first heron MAJORS=2"). The worker made it with the stand-in `claude` between 10:12 and 10:21 AM ET; its plan line was "Wanted: a calm picture of a heron standing in shallow water". No heron exists in terminal-pet's files or git history.
- `plans/phone/01-r66-loop-page-p1..p5.png` show that fixture's page: every piece is a grey text box, the faults are placeholders ("wanted wanted thing 1; shown instead shown thing 1"), and the page holds 0 `<img` tags.
- `judge-loop.py page` shows a piece by extension: `show_files` (lines 1042–1055) writes `<img src="<path relative to the page>">` for .png/.jpg/.jpeg/.gif (`IMAGES`, line 51) and a `<pre>` of the first 20000 characters for anything else. The picture is linked, not embedded, so a page copied elsewhere loses its pictures. Judges get pictures as base64 (lines 345–352).
- Unverified: whether any real run's `plans/loop/` with picture pieces survives. `find /tmp -maxdepth 7 -path "*plans/loop*" \( -iname "*.png" -o -iname "*.svg" \)` found nothing; `find /home/jaxon/files -maxdepth 5 -type d -path "*plans/loop"` timed out at 30 s. The worker's blue-circle smoke test left only `round-0` and no page.
- `plans/phone/02-r66-slowpoke.png` (780x240) shows only the typed command, none of its output.
- Ways to put real pictures on the page the user sees: (1) a real loop run on a picture task (about $11 a round); (2) a recorded fixture whose `out/` holds real PNGs; (3) pictures embedded in `page.html` as data: URIs so a copied or captured page keeps them. Recommended: the page comes from a real run with picture output, with data: URIs added.

## B. terminal-pet today

- `plans/PLAN.md` is the capybara live-motion plan (changed 12:40 PM ET today), with no `## Judged loop`. `plans/EVAL.md` (12:40 PM ET) says "rerun worker" for that plan. `plans/loop/` does not exist. Branch `main`, tree clean, HEAD 0b91570.
- Pets: Squid, Cat, Dog, Capybara (`Kind::ALL`, `src/pet.rs:136`). Capybara: 13 `Idle` variants (Walk, Graze, Lie, Nap, Soak, Bird, Stretch, Shiver, Turn, EarShake, Yawn, LookLeft, LookRight; `src/capybara.rs:266-343`), a mud roll on space, a melon on f, a chin scratch on p. Dog: Sniff, Dig, Nap, EarScratch, TailSpin, Bark, an 8-pose roll, fetch, a biscuit. Cat: Stretch, Groom, SlowBlink, sneeze, LookLeft, LookRight, a laser zoom, a treat.
- A new pet adds `src/<pet>.rs` and `src/<pet>_art.rs`, a `Kind` variant in `src/app.rs`, an arm in `Kind::pet()` and an entry in `Kind::ALL` (`src/pet.rs:125-136`), the `--pet` name and help in `src/lib.rs:350-396`.
- The only headless recorder is `plans/r8/venv/bin/python -I scripts/capy_record.py [animation …] --out DIR` (62 ms ticks, 96x22 pane, one `capy-motion-<animation>.png` per animation). It is hard-coded to the capybara (`capy_record.py:102`, `CAPY_IDLE`). Its time was not measured; its windows add up to about 80 s for 10 animations.
- Tests: `scripts/check.sh` (`cargo test`, clippy, fmt). Last run passed 150 tests; `cargo test` alone took 114 s.
- No Slowpoke, Pokémon or heron file exists. Reference pictures on disk are capybara photos only (`plans/r8/ref/`).

## C. Who makes the run, and the usage guard

- The guard counts worker sessions only: 2 headless sessions at once, 30 launches a day per project (`hooks/usage-guard/usage_guard.py:34`). A project is the git root above the session's folder, so a worker started in terminal-pet uses terminal-pet's 30; a claude-config worker that `cd`s there most likely uses claude-config's (read from the code, not observed).
- Used on 2026-12-12 at 12:41 PM ET: claude-config 11 of 30, terminal-pet 17 of 30 (13 left, about 3 rounds at 4 launches each). Only the user can lift the cap: `guard allow <2h|45m|until 9pm>`, at most 24 h, refused inside a Claude session.
- run-agent starts an agent in another folder: `mcp__run-agent__run` with `dir`, or `/run-agent planner "<prompt>" in /home/jaxon/files/terminal-pet` (`skills/run-agent/SKILL.md:49-52, 70-73`). It replaces the calling pane.
- `judge-loop.py` reads the first `plans/PLAN.md` at or above the working folder (`find_root`, lines 68–76). `agents/worker.md:121` says "Do not edit `plans/PLAN.md`". `agents/planner.md:222` writes the loop section only after the user sets a time limit.
- Capybara round 13: $132.63 over 36 judged sets, about $11 a round, 25–35 min a round, so about 2 rounds an hour and $22 an hour in judges.
- Routes: (a) this repo's worker writes terminal-pet's plan and runs the loop there: against worker.md:121, overwrites the capybara plan, no planner asks for the time limit. (b) this plan's last step starts terminal-pet's planner through run-agent with a ready prompt: each project's planner and worker follow their own rules and terminal-pet's own launches are used. (c) the whole plan moves to terminal-pet: claude-config loses its acceptance check. Recommended: (b).

## D. Slowpoke references

- Official artwork (standing, front three-quarter): `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/79.png` (126460 bytes); the same file is at `https://assets.pokemon.com/assets/cms2/img/pokedex/full/079.png`.
- Pokémon HOME 3D render: `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/home/79.png`. Dream World vector: `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/dream-world/79.svg`.
- Terms: the repo's LICENCE.txt says "All image contents within are Copyright The Pokémon Company". The pictures stay local and uncommitted.
- Looks: thick four-legged body, light pink; long tail with a white tip; rounded cream snout; curled ears; blank, vacant eyes.

## E. Practices from the capybara loop that apply

- Apply: capture real 62 ms timed sheets, one `$LOOP_OUT` subfolder per animation group; anchors made before `check` (`wrong-damaged`: the first Slowpoke with one part broken; `wrong-offsubject`: the capybara's sheet; one `ref-` picture); one change per candidate; neutral judge prompts that allow zero faults.
- Already in `judge-loop.py`: keep-or-reset, the confirm filter, the second judging before a pass.
- Do not apply: CAPY_ANATOMY, tracing frames from photos, the 5% parameter rule, blind animal naming, the posture `measure`.
- Risks: with about 30 piece-verdicts a good drawing passes half the time only if a false major comes up under 2.3% of the time, so 6 to 8 sheets, not 25; about 7 rounds a day under the cap; the guard command adds about 2 min per kept candidate.
- Sources: `/home/jaxon/files/terminal-pet/plans/research/loop-stall.md`, `critical-judge.md`, `capybara-live-motion.md`; `plans/research/capybara-loop-review.md`.
