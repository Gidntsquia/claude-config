# Capybara live motion: why it reads as stilted

Answers: why the capybara's animations feel unnatural and stilted live, frame counts and timings per animation, foot sliding, pops, idle life, how to record motion with real timing, mechanical motion checks, fixes.

Researcher's report, 2026-12-12, 9:55-10:01 AM ET. Recordings (96x22, seed 7, 22 s each) and the scripts `rec.py`, `an2.py` are in `/tmp/claude-1000/s/440867016844/scratchpad/motion/` (a scratch folder a reboot can clear).

## Frames and timing per animation

Rest poses are picked from 37 templates (`src/capybara_frames.rs`, keyed in `Frame::key`, `src/capybara_art.rs:749-773`); nothing is warped at run time.

- Walk: 8 templates, frame = floor(step) mod 8 (`capybara_art.rs:763`). `step` advances 8 frames per `stride_cols` (`capybara.rs:557-559`, `capybara_art.rs:563-565`, `STRIDE` 51 px): at 96x22 about 22 columns per cycle, 2.8 columns per frame. At `WALK` 4 cols/s (`capybara.rs:183`) each frame is held about 0.7 s, a cycle 5.6 s. `walk_len` 4-8 s (`capybara.rs:483`).
- Graze: one head-down template. `head_down` ramps over 0.6 s (`capybara.rs:825`) but the key is `head_down > 0.5`, so the head drops in one cut. Jaw sin(t·6) (`capybara.rs:864-870`). 4.6 s (`:329`); graze walk 0.8 cols/s (`:185`).
- Stretch: 2 templates plus standing, `round(stretch*2)`, ramp 0.3 s (`:809`), 2 s (`:332`).
- Sit up, get up, lie down: 3 in-between templates per change, linear over `SIL_T` 0.5 s (`capybara.rs:403, 621-639`), floored to quarters (`capybara_art.rs:626-647`).
- Lie and nap: 1 template, 8 s (`:330`); nap `flop` 0.5 s (`:683`).
- Soak: 1 template. Wading in uses standing walk frames while the sprite sinks: `WADE_IN` 0.4, then `SETTLE_SECS` 1.6 (`capybara_art.rs:445-447`, `capybara.rs:540-548, 720-766`). Soak 10 s (`:331`), shiver 1 s (`:333`).
- Roll on `space`: 7 poses at an even `ROLL_STEP` 0.55 s = 3.85 s (`capybara.rs:155-173, 792-801`), about 5 distinct templates (`capybara_art.rs:629-636`). Mud roll is the same flop.
- Melon: 1 s flight, 1.5 s chewing sin(t·9) (`capybara.rs:177-179, 864`).
- Turn 1.6 s eased over 0.25 s; ear shake 1.2 s (`:334-335, 811, 873-879`).

## Tick rate

About 16 fps (`FRAME` 62 ms, `src/lib.rs:29`; one update and draw per tick, `lib.rs:328-344`). Body poses are held about 11 ticks per walk frame, 2 per in-between, 9 per roll pose. Only the body's x, the jaw and the ear change every tick.

## Walking and idle life

- The body glides at a constant 4 cols/s at sub-cell offsets (`capybara.rs:704-711`), starting and stopping at full speed. Turning is an instant mirror (`face = d.signum()`, `:709`; flips at the range ends, `:713-715`).
- Foot sliding: legs change every 2.8 columns of travel, so planted feet ride forward about 0.7 s and snap back at the next frame.
- The 96x22 walk track is 6-8 columns (`walk_overhang`, `capybara_art.rs:214-221`), so each leg of the trip shows 2-3 of the 8 walk frames before the turn.
- Blink 0.35 s every 4-8 s (`capybara.rs:181, 613-648`). Breathing is a 1 px back rise for 0.8 s of every 3.2 s, seated only (`capybara_art.rs:971, 1054-1060, 1283-1285`); standing, walking and lying have none. Ears move only on a flick, watch or shake; the head only in look and yawn idles.

## Pops with no in-between

Graze head down/up (`capybara_art.rs:768-770`); chin scratch (`chin > 0.5`, and no chin template exists, `:776-796`); stretch (3 levels); roll Side→Back, Twitch→TipBack, TipBack→Settle; every turn-around; walk start and stop; wade-in's swap to the soak template at sink 1.0.

## Easing

- `ease()` (smoothstep, `src/app.rs:361-364`) is applied to `head_down`, `stretch`, `turn`, `chin`, `flop` (`capybara.rs:885-905`) and lost wherever the key thresholds or rounds. The silhouette k is linear, roll poses even, walk speed constant. No anticipation or follow-through; `LIE_STEPS` (`scripts/capy_parts.py:2273`) is the one overlapping action.
- Cat and dog walks are procedural: `step = t*9` drawn every tick through sin/cos curves (`src/cat.rs:441`, `src/cat_art.rs:299-394`, `src/dog.rs:916`, `src/dog_art.rs:1786,1859`), a 0.70 s stride at about 11 drawn frames per stride.
- The dog's roll uses uneven times, `ROLL_TIMES` [0.45, 0.3, 0.2, 0.35, 0.2, 0.3, 0.35, 0.4] (`src/dog.rs:365-367`); it turns over `TURN_T` 0.25 s (`dog.rs:226`).

## Recording

- Get-up (sit→stand) about 0.43 s, left edge 56→35 columns in 4 steps. Sit-up (lie→sit) 0.37-0.41 s, 5-7 columns per step. Lie down 0.55 s. Lying 8.0 s with only blinks. Standing holds about 3 s before and after the walk (cause not found in the code). Every capture where the body moved also changed its outline (resampling shimmer).

## Ranked causes

1. Walk legs change every 0.7 s while the body glides every tick: feet skate then snap, and a 6-8 column trip shows 2-3 poses before an instant mirror turn.
2. Nothing moves between transitions: lying 8 s and standing about 3 s with only blinks.
3. Even, unshaped timing: 3 linear in-betweens in 0.4-0.5 s for large changes, an even 0.55 s roll, full-speed starts and stops.
4. Threshold pops: graze head, stretch, chin, wade.
5. Outline shimmer from sub-cell resampling while moving.

## Fixes that fit this renderer

- Lock travel to the stride: derive x from `step`, or move x only on frame changes, so planted feet stay put.
- Faster cadence: Muybridge Plate 746 is about 1 s per stride (`plans/research/capybara-motion.md:6`, an estimate; no published capybara stride frequency was found). Switching templates faster needs no new art; 12-16 walk templates or 2 more in-betweens is a `capy_parts.py splice` job (about 3 min).
- Uneven holds as `dog::ROLL_TIMES`; `ease()` on `sil.k`; a dip before the get-up; the head lagging by one in-between.
- Breathing (`lift` in `Frame`) in every pose, ear flicks, a head bob with the walk.
- Speed ramps at walk start and stop; a turn through a pause or a frame.
- Recommended first: stride-locked travel, faster walk cadence, breathing and ear life in every pose.

## Checking motion

- A model judge takes images only (`/home/jaxon/files/claude-config/plans/research/judge-loop-task-fit.md:64-69`); executable checks beat a video judge (92.6% vs 78.4%, line 23). A judge can read a timed contact sheet (frames every 62 or 100 ms with timestamps).
- Mechanical checks: planted-foot drift per tick (0 columns); travel per walk cycle over `stride_cols` (1); longest hold with no change in an awake pose (about 1.5 s); largest per-frame move of the silhouette's edge (2 columns); walk template changes per second (2-3 or more); in-between spacing follows an ease curve; a turn has at least 1 intermediate frame.
- `scripts/capy_gif.sh` writes a GIF at a fixed 100 ms per frame but spawns `tmux capture-pane` per frame (about 0.5 s each on this machine), so its timing is false. `rec.py` (one Python process on one `tmux -C attach -f no-output` client) reached about 20 captures/s and writes `NNNN.ans` plus `times.json`. `/usr/bin/ffmpeg` and Pillow 13.0.0 (`plans/r8/venv`) are installed; ImageMagick is not.
