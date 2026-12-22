# Capybara visits: what looks wrong and where it is drawn

Answers: why a visiting capybara looks wrong in the cat, dog and squid panes, how guests sit in the capybara's pane, which code sizes and places guests, how to run a visit headlessly, which tests cover visits.

Researcher's report, 2026-12-12, 10:01 AM ET. Captures are in `/tmp/claude-1000/s/440867016844/scratchpad/visit/` (a scratch folder a reboot can clear), named `<guest>-in-<host>-<WxH>-h-t11.{txt,ansi,png}`. Ignore `capybara-in-cat-60x20-h-t11.png` and `cat-in-capybara-60x20-h-t11.png`: they are from a first run where two pairs shared a link folder; the `.txt`/`.ansi` files and the 96x22 PNGs are from the clean run.

## Where it is drawn

- Guest capybara: `CapyPet::guest_body` (`src/capybara.rs:1228-1284`) and `CapyPet::draw_body` → `art::draw_capy_into` (`src/capybara.rs:1287-1291`; the pool clip is passed only when the host is a capybara). `render` sends each body to its own kind's `draw_body` (`src/art.rs:402-409`).
- The host sizes and places a guest through its own `guest_fit`. Dog: `Kind::Capybara => (0.75, 0.0)` (`src/dog.rs:1455`). Cat and squid have no `guest_fit`, so the trait default `(1.0, 0.0)` applies (`src/pet.rs:84-86`): full size.
- Capybara as host: `CapyPet::guest_fit` (`src/capybara.rs:1179-1196`: cat about 0.75 of the seated dog's height, squid, dog 0.78, capybara 0.85). `stage` (`src/capybara.rs:1198-1202`) is `(pool.x1 + 2, w - 1)`, the bank right of the hot spring. `visit_scale` (`src/capybara.rs:1203-1216`) is 1.0 when the bank's width over the sum of every body's reach is at least 0.85, else that ratio (capped at 1, never under the engine's `target`). `host_x` clamps the host onto the bank (1217-1227). There is no `guest_x`, so guests keep evenly spaced slots.
- `bodies()` pushes the host last (`src/social.rs:1227-1233`), so the host is drawn over its guests.

## What each capture shows

- Capybara in the cat's room: full size. At 96x22 it fills rows 1-17, taller and about 1.5 times wider than the cat, covers the window and the cat tree, head at the ceiling; seated sprite facing the cat. At 60x20 its body runs about 4 rows below the cat's paw row, over the floor line into the rug.
- Capybara in the dog's yard: far left, on top of the doghouse (the doghouse shows only at the edges). At fit 0.75 it is about as tall as the dog and wider (17 rows by 27 columns at 96x22). Feet level with the dog's. Seated sprite.
- Capybara in the squid's tank: full-size seated capybara in the water on the left (rows 1-17 at 96x22), about twice the squid's size, feet on the sand/kelp row.
- Cat in the capybara's pane: the cat's slot is left of the host at the pool's rim; the host is drawn over the cat's right half, and at 60x20 only the cat's left half shows. The cat's feet are a row below the bank, on the pool row (row 18 at 96x22).
- Dog in the capybara's pane: the host covers the dog's right third; at 96x22 the dog stands with its feet over the pool's water (pool at rows 17-18, columns 42-75).
- Squid in the capybara's pane: half hidden behind the host's chest and head, floating over the pool's rim.
- In all six: the visiting capybara never walks, grazes or idles. Its guest `CapyPose` is `Default` except face, chin, look and ear (`src/capybara.rs:1240-1259`): a still seated sprite that blinks every 5 s and twitches an ear when barked at or startled. Facing comes from `g.side`; the coat is its own look.
- The capybara's own pane while it is away shows the empty riverbank and pool with "Out visiting!" and a footer without `[space]`/`[v]`/`[c]`. That looks right.

## Ranked: what "doesn't look right" most likely means

1. Giant in the cat's room and the squid's tank: full size because neither has a `guest_fit` for it.
2. In the dog's yard it sits on the doghouse and is as big as the dog.
3. It is a still seated sprite that never moves, while cat and dog guests are lively.
4. In its own pane, guests stand on the pool rim half hidden behind the host, because `stage` is only the narrow bank and the host is drawn last.

## How the cat and the dog handle it

- The dog's `guest_fit` (`src/dog.rs:1436-1456`) sizes each guest kind to about 3/4 of the seated dog (`seat_dims`, `squid_guest_size`) and puts its feet on `dog_art::ground` through the row shift; `guest_x`/`guest_drift` keep guests on the open lawn (the squid off the doghouse); it has `visit_scale` and `host_x`.
- The capybara host copies the dog's cat and squid formulas (`src/capybara.rs:1181-1192`) but has no `guest_x` keeping guests off the pool or out from behind itself.
- The cat has no visit hooks, so every guest is full size there. A cat guest in the dog's yard also hangs below the lawn at 60x20 (`cat-in-dog-60x20-h-t11.txt`).
- Researcher's recommendation: a `guest_fit` arm for `Kind::Capybara` in the cat's room and the squid's scene at about 3/4 of the host's height with its feet on the host's ground row; a dog `guest_x` arm keeping the capybara off the doghouse; a capybara-host `guest_x` or wider stage keeping guests on the bank beside it.

## How the guest differs from the capybara at home

Second pass, 10:06 AM ET, after the owner said "It looks visually weird; it's a totally different model from the normal capybara". Captures in `/tmp/claude-1000/s/440867016844/scratchpad/guestmodel/`.

- Same drawing path and same seated sprite: `draw_body` → `art::draw_capy_into` → `draw_capy` → `Sprite::new`/`draw_sprite` (`src/capybara.rs:1287-1291`, `src/capybara_art.rs:1922-1980`), same glyphs, coat, head, eye and ear; scale is uniform on both axes (`src/capybara_art.rs:897-905`). The look is carried over the wire (`ARRY {c}`, `src/link.rs:53, 84`; `breed: g.color`, `src/capybara.rs:1237`).
- Pose: the guest's `CapyPose` leaves `sil` at `Sil::Sit` with `walking` false and `step`, `head_down`, `stretch`, `sink`, `flop` at 0 (`src/capybara.rs:1240-1259`), so it is always the seated egg, which is drawn without a rig (`rig = (!seated).then(|| Frame::cached(p))`). At home the pet sits for its first 10-25 s (`next_idle`, `src/app.rs:369`), then mostly shows standing, walking, grazing, lying and soaking side views from `capybara_frames.rs` (`capy_pick_idle`, `src/capybara.rs:428-466`).
- Facing: home faces left toward the pool (`face = -1`, `src/capybara.rs:409`); the guest faces the host (`src/capybara.rs:1232`).
- Size: `scale` is the host's `app.scale * guest_fit.0` (1.0 at the cat's and squid's, 0.75 at the dog's); at 0.75 the resample is coarser: a straighter back, the legs run together.
- Ground: `dy` is `g.fx.dy + fit.1` (`src/capybara.rs:1263-1264`), so the feet are on the capybara's own `feet_row`, not the host's ground; no grass, bank or pool is under it.
- Blink is a fixed `tt % 5.0 < 0.15` (home: every 4-8 s); no breathing or other motion.
- Colour: in the dog's yard the coat looks darker and greyer than at home. Cause not found (`fx.dark` is set only by a play effect, `src/social.rs:1327-1331`).
- A guest can stand, walk and graze with the existing templates: `guest_body` has `app.t + g.t0`, `g.x`, `g.phase` (Entering/Present/Leaving, `src/social.rs:48-52`), `g.from_x`/`g.to_x` and `g.side`, and `Frame::key`/`Frame::cached` use no home-only state (`src/capybara_art.rs:749-800`).
- Cat and dog guests do not walk either, but have small timed motions: cat `tail_tw`, `wiggle` (`src/cat.rs:700-745`); dog wag 1.5 s of every 7 s (`src/dog.rs:1550-1560`).
- Ranked causes of "a totally different model": always the seated egg; wrong size and no ground of its own; facing the other way; never moving.

## Why the owner saw "literally a different model": stale host panes

Third pass, 10:09 AM ET.

- A guest is drawn by the host pane's process with the host's own capybara art; the wire carries only the look number (`ARRY {c}`; messages are `<pid> <TAG> [arg]`, `src/link.rs:44-95`; `on_arrive(from, c, Kind::Capybara)`, `src/social.rs:502`). The protocol has no version field, so old and new builds accept each other's visitors.
- Running at 10:09 AM ET: dog (pid 3513), cat (pid 4596) and squid (pid 5985), started 2026-12-11 9:03 AM ET in the default tmux server, each with `/proc/<pid>/exe` = `~/.cargo/bin/terminal-pet (deleted)`: a binary built 2026-12-09 4:30 PM ET (1398240 bytes), 5 minutes after commit 047e6e3 (round 11 panel round 3) and before every round-12 and round-13 capybara commit.
- The capybara pane (pid 513311) started 2026-12-12 9:48 AM ET from the current build (1:41 AM ET, identical to `target/release`).
- So the visitor was drawn as the round-11 capybara: `BROWN` 9A663C / `LIGHT` C89868 / `DARK` 5A3A22 (lighter, yellow-orange; today 8A5E44 / CA9672 with near-black lower legs), a 96-column seated grid (85 today), before the 028 box head, raised belly, neck and throat and the photo-fitted seated egg. Its frames: `plans/stills/capy-r11-*-strip.png`; today's: `plans/stills/capy-r13-*-strip.png`.
- Guest and home drawing were never separate code: `guest_body` dates from 053da83 (2026-10-24) and `draw_body` calls `art::draw_capy_into` at 047e6e3 as today. No second sprite table, no guest art function, no fallback for an unknown kind (`decode` returns None, `src/link.rs:95`).
- There is one binary, `terminal-pet`; no `squid-pet` on PATH (`plans/EVAL_NOTES.md` line 5 is out of date). No alias or script starts pets.
- Researcher's recommendation: restart the three host panes from the current binary; optionally a build version in `Hello` so a mismatched host can warn.

## Running a visit headlessly

- Start both pets with the same short `XDG_RUNTIME_DIR` (the socket is `$XDG_RUNTIME_DIR/terminal-pet/<pid>.sock`, `src/link.rs:108-141`), host first, then press `v` in the guest (`src/lib.rs:254` → `app.visit_key()`, `src/social.rs:249`). Each pair needs its own folder: in a shared one the visitor goes to a random neighbour.
- Per pair: `tmux -L <name>-h new-session -d -x W -y H "env XDG_RUNTIME_DIR=<own dir> target/release/terminal-pet --pet <host> --seed 7"`, wait 1.5 s, start the guest the same way, wait 1.5 s, `send-keys v`, then `capture-pane -p` and `-e -p` at +5 s and +11 s.
- `plans/r8/venv/bin/python -I scripts/ansi2png.py in.ansi out.png` works, about 10 s per file.

## Tests

- Capybara as host: `reactions_to_visitors` (`src/capybara.rs:2047`), `a_guest_gets_the_host_up_and_out_of_the_pool` (2065). Neither checks overlap, ground row or the pool.
- Capybara as guest: only the wire encode/decode tests (`src/link.rs:252, 268`).
- The dog's (`a_visitor_sits_beside_the_dog` `src/dog.rs:2415`, `a_cat_visiting_at_split_size_shrinks_nobody` 2375) and the cat's (`cat_and_squid_visit_each_other` `src/cat.rs:1011`) never use `Kind::Capybara`.

## Not verified

What `space` shows while the capybara is away. In the code `Key::Play` → `Throw::Splash` → `send_splash` (`src/social.rs:321-324, 386-405`) sends `Msg::Splash` to a neighbour and the host's `on_splash` reacts; the visiting capybara has no roll or splash pose of its own, only `mud: g.splash/2` when hit by another's splash (`src/capybara.rs:1263`). No live capture was taken, and whether an away gate runs first was not checked. `ARRY` is only the arrival message (`src/link.rs:53, 84`).
