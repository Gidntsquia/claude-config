# What added frame time a player feels, and what Panorama offers to spread work

Answers: how many ms of script in one frame a player feels at 60, 144 and 240 fps, what slice size and slow-tick threshold to plan against, whether Panorama runs jitless, whether $.Schedule(0) waits a frame, which ways of spreading main-thread work fit a Panorama script.

Looked up Dec 17, 2026, 7:10 PM ET.

## Frame budgets

1000/60 = 16.7 ms, 1000/144 = 6.94 ms, 1000/240 = 4.17 ms. A 10 ms slice is 60% of a 60 fps frame, 144% of a 144 fps frame, 240% of a 240 fps frame.

## Published figures for a felt spike

- NVIDIA Research / Claypool et al., "Variable frame timing affects perception of smoothness in first-person gaming": frame-time variation hurts perceived smoothness at 12 ms and has little effect at 4 ms; ratings follow the longer frames. https://ar5iv.labs.arxiv.org/html/2306.01691 (sine-wave variation, not single spikes: the nearest published figure, not an exact threshold).
- NVIDIA developer blog: "it's the long frames that you notice"; stutter is judged by frames over a threshold, not the average. https://developer.nvidia.com/content/analysing-stutter-%E2%80%93-mining-more-percentiles-0
- web.dev RAIL: 10 ms of script per frame at 60 fps. https://web.dev/articles/rail
- web.dev: a long task is over 50 ms. https://web.dev/articles/optimize-long-tasks
- React's scheduler yields every 5 ms (`frameYieldMs = 5`).

## Slice and threshold to plan against

- Slice: 4 ms (one 240 fps frame, the level the study rates as little effect, near React's 5).
- Slow tick: keep 8 ms as "felt" (just over one 144 fps frame, so such a tick at least doubles it) and add a count at 4 ms.

## Panorama facts

- unverified: that `$.Schedule` callbacks run on the thread that presents the frame. No doc says so; Deadlock's `panorama_strings.txt` has `CUIEngine::RunFrame` and `CUIEngine::RunScheduledDelegates`, so scheduled script runs inside Panorama's per-frame loop with no worker hand-off.
- unverified: that `$.Schedule(0, fn)` runs `fn` on the next frame. No doc; delegates run once per `RunFrame`, so one slice a frame is the likely ceiling.
- V8 is 11.9.169.6 and very likely interpreter-only: `v8system_strings.txt` holds " --jitless" beside `SetFlagsFromString`. Fits the measured 16x against Node.
- No worker, setTimeout or idle callback exists; the timing tools are `$.Schedule`, `$.CancelScheduled`, `$.DispatchEventAsync`. A `FrameTime` function exists in the strings ("the time this frame started"); its object is unconfirmed.

Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-Deadlock/master/game/bin/win64/panorama_strings.txt (lines 1570-1574, 2173, 2338, 2349, 2363, 3458), `v8system_strings.txt`, `v8_strings.txt` in the same folder.

## Approaches, ranked for a script with only $.Schedule

1. Do less work: precompute at build time, cache, skip unchanged ticks. Removed work cannot stutter.
2. Smaller fixed time slices, one a frame, with a deadline checked inside the loop.
3. Move work to moments the screen is static or covered: load, before the cards show, between rounds.
4. A budget tied to measured frame time (`FrameTime`): adaptive, rests on an unproven API.
5. A fixed item count per frame: blind to the interpreter's speed.

## Practices from the earlier lag research that apply

- Rank fixes by measured share before changing anything; name the single largest step.
- Time offline on the game's path, 3 runs for the noise; translate with the measured ratio.
- Prove no call changed with `npm run golden -- --diff` and `npm run yardstick`.
- Test through the game's own path (the earlier cache test passed while the game path missed).
- Speed in the game is proven only by the user's next match log.
- Try one new API alone in one match because of the crash risk.
