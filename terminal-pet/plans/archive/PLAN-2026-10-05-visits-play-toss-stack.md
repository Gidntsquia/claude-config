# Spec: squid-pets in different terminals visit, play, and toss things to each other; key presses stack

## Ask
"I want to add a way for squid-pets going in different terminals to interact with each other, maybe even play with each other before going back to their own terminals"

Answers:
- Interaction: Visits + messages (a squid swims off the edge of its own terminal, leaving just water and bubbles, shows up in another squid's terminal, they play there, then it swims home; between visits they also toss small things across)
- Reach: Same computer (any squid-pet started by you on this machine finds the others automatically; no network, no setup)
- Trigger: On its own + a key (a resting squid sometimes decides to visit; a key such as `v` sends yours now)
- Right result: Never in two places; Guest looks like itself (own color incl. blue-ringed rings, told apart from host); Always comes home (host closed or killed mid-visit: guest back home within a couple of seconds, no squid lost); Solo unchanged
- Play during a visit: Chase and dart; Tentacle high-five; Ink tag; Color flash chat
- Two on screen: Depends on window (both full size if the terminal is wide enough, otherwise both shrink)
- Messages: Share the fish; Bubbles on their own; Ink from play; "Pressing feed or pet or play multiple times should be additive instead of only running the last thing you pressed"
- Visit rules: ~20 s, party allowed (several guests can be in one terminal and all play together; either owner can press the visit key to end it early)
- Mixed keys: All at once (reactions layer, each runs its full length, nothing is cancelled)
- Same key: More and longer (each press adds another fish / heart burst / ink cloud and extends the reaction)
- Limit: "Cap at around 5 per small window of time, and don't reference it. A user wants to get more reactions, but doesn't want it to get super chaotic"
- With others: Keep sends modest (at most one fish and one ink puff sent per few seconds no matter how much you mash)

## What to build
Every `squid-pet` a user runs on one machine finds the others on its own. A resting squid now and then (or on `v`) swims out the side of its terminal, appears in a neighbor's terminal in its own colors, plays with the host for about 20 seconds (chase, high-five, ink tag, flash chat), then swims home. While it is away its home shows the empty sea. Several guests can be in one terminal. Between visits, squids toss a fish, a bubble stream, or an ink puff into a neighbor's terminal. Separately, `f`/`p`/space stop replacing each other: reactions layer, repeat presses add more and last longer, with a quiet cap. One squid-pet alone behaves as today apart from that stacking.

## Facts
- Read `src/app.rs`, `src/main.rs`, `src/art.rs`: one `State` enum holds the current reaction and `App::start` replaces it (Feeding 3.0 s, Petting 2.6 s, Playing 3.4 s), so today a second key press cancels the first. One squid is sized to 80% of window height in `art::geo`. Frame time is 62 ms. Keys in use: `f p space c q Esc Ctrl-C`; `v` is free. Args are hand-parsed; unknown args exit 2.
- `Cargo.toml`: crossterm 0.29, ratatui 0.30, rand 0.9, edition 2024. Release workflow builds Linux x86_64 only. User runs on WSL2.
- Last eval (2026-10-04, color presets): verdict ship, nothing unmet. Carried from "User said": a stale binary in `~/.cargo/bin` caused "unknown argument"; the installed copy must be refreshed after a build.

## Requirements
Finding each other
1. Squid-pets started by the same user on the same machine see each other within 2 s of launch, with no flag or setup. Nothing is reachable from other machines or other users. (user)
2. A squid-pet that quits, or is killed with `kill -9`, stops counting as a neighbor within 2 s; leftovers from a dead process never create a phantom neighbor. (user: always comes home; default: 2 s)
3. `--solo` turns all of this off. If the machine cannot support the local link, the app runs solo without an error. (default)

Visits
4. Start: pressing `v` sends your squid to a random neighbor whose squid is at home. On its own, a squid that has been idle and at home decides to visit every 60–120 s (random) when such a neighbor exists. A squid that is hosting does not leave. If two squids set off for each other at once, exactly one goes. (user: key + own; default: timings, tie rule)
5. `v` with no neighbor shows "No one around..." for 2 s and nothing else happens. (default)
6. Leaving: the squid swims out a side edge over about 1.5 s. It appears in the host terminal, entering from a side edge, only after it is fully off its home screen. At no moment is the same squid drawn in two terminals. (user)
7. While away, home shows waves, seaweed and bubbles with no squid, and the feelings line reads "Out visiting!". `f`, `p`, space do nothing at home while away. (user: empty water; default: text, keys)
8. The guest is drawn in its own current preset, including blue-ringed rings and their flash. On arrival the host's feelings line shows "A <color> friend is here!" for 3 s and a `guest` tag floats above the guest for 3 s. The guest uses the host terminal's color mode and `--ascii` setting. (user: looks like itself; default: text, tag)
9. Size: if the window is wide enough for every squid present at today's full size side by side without overlap, all are full size. Otherwise all shrink equally until they fit; the change eases over about 0.7 s, and the host returns to full size when the last guest leaves. (user)
10. Party: a terminal accepts any number of guests; all present squids take part in play. A terminal showing the "too small" message accepts none. (user; default: too-small rule)
11. A visit lasts about 20 s from arrival, filled with play moves of about 4 s each in random order, at least three different ones per visit: (user)
    - Chase and dart: one darts away, the other(s) follow, then roles swap.
    - Tentacle high-five: they drift together until arm tips touch; hearts rise between them.
    - Ink tag: one squirts an ink cloud at another, which dodges or is darkened for about 1 s, then squirts back.
    - Color flash chat: they pulse brighter in turns; a blue-ringed squid flashes its rings.
12. Ending: after about 20 s the guest swims out a side edge and then reappears at home from a side edge. Pressing `v` at the guest's home recalls it at once; pressing `v` in the host terminal sends every guest home. (user)
13. In the host terminal `f`, `p`, space act on the host squid only. (user did not pick "keys reach the guest")
14. Always comes home: if the host terminal is closed or killed mid-visit, the guest reappears at home within 2 s. If the guest's home is closed or killed, the guest leaves the host screen within 2 s. (user)

Messages between visits
15. Share the fish: on a feed, with a neighbor present, about 1 time in 3 the squid tosses a second fish out a side edge; it arrives in one random neighbor's terminal, whose squid grabs it and puffs up with "Yum!". (user; default: 1 in 3)
16. Bubbles: every 45–90 s (random) a squid with a neighbor blows a stream of about 6 bubbles that leaves the top of its terminal and rises from the bottom of one neighbor's, whose squid looks toward them. (user; default: numbers)
17. Ink from play: space also sends a small ink puff into one random neighbor's terminal; that squid startles (short jolt, "Eep!"). (user; default: text)
18. Sends are limited to one fish and one ink puff per 5 s per terminal, however fast keys are pressed. Things arriving from neighbors layer on top of what the receiving squid is doing and never cancel it. Nothing is sent to or from a terminal whose squid is away. (user: modest; default: 5 s, layering, away rule)

Stacking key presses
19. `f`, `p`, space reactions run at the same time: pressing one never cancels another, and each runs its full length (fish drop and grab, hearts and blush, ink and darting can all be on screen together). (user)
20. Pressing the same key again while its reaction runs adds another fish / burst of hearts / ink cloud immediately and extends that reaction by about 1 s. (user; default: 1 s)
21. At most 5 presses of a given key count within any 3 s; further presses in that window are ignored with no message or other sign. (user: cap ~5 per small window, not referenced; default: 3 s, per key)
22. The feelings line shows the message of the most recent counted press. `c` still recolors without affecting reactions. (default)

Rest
23. With one squid-pet running, or with `--solo`, behavior matches today except for requirements 19–22. `--seed` still gives the same solo behavior on every run. (user)
24. `--help` and README list `v` and `--solo` and describe visits, messages and stacking. (default)

## Constraints
- Stack: existing Rust crate (crossterm + ratatui + rand 0.9), hand-written arg parsing. Prefer the standard library for the local link; add a dependency only if std cannot do it.
- Local only: no TCP/UDP listening, nothing written outside the user's own runtime/temp directory, files private to the user and removed on clean exit.
- Must work on Linux and WSL2; macOS should work or fall back to solo.
- Terminal is always restored on quit, also when a neighbor dies mid-visit.
- Truecolor / 256-color / `NO_COLOR` / `--ascii` rules apply to guests and to all new effects.
- Idle CPU stays ≤2% in `top` per process with three running.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` passes.

## Acceptance criteria
Observe with two or three tmux sessions (`tmux -L x`, 120×40) and `capture-pane -p` / `-e`.
- [ ] Two started: `v` in A makes A's squid exit a side edge; captures every 0.2 s never show A's body colors in both panes at once; A then shows no squid and "Out visiting!".
- [ ] B shows two squids, the guest in A's colors (`--color purple` in A, red in B: both RGB sets present in B), plus "A purple friend is here!" and a `guest` tag for about 3 s.
- [ ] Guest `--color blue-ringed`: ring glyphs appear on the guest in B and brighten during flash chat.
- [ ] Over one visit, captures show at least three of the four play moves (darting apart and following, hearts between touching arms, ink cloud and a darkened squid, alternating brightness).
- [ ] Visit ends on its own after about 20 s (±5 s) and A's squid is back home; `v` in A mid-visit and `v` in B mid-visit each end it within about 3 s.
- [ ] Left alone for 5 minutes, two squids make at least one visit without any key press.
- [ ] `kill -9` of B mid-visit: A's squid is back in A within 2 s. `kill -9` of A mid-visit: the guest is gone from B within 2 s and B keeps running. Relaunching afterwards finds neighbors normally.
- [ ] Three started, A and C both visit B: B shows three squids together; in 120×40 they are smaller than solo size and do not overlap at rest; B's squid returns to full size after they leave. In a 300×80 pane two squids stay full size.
- [ ] `v` with one squid-pet running shows "No one around..." and the squid stays.
- [ ] Feeding A 10 times (spaced 6 s) sends a fish to B at least once and B shows "Yum!"; mashing `f` 20 times in 5 s sends at most one.
- [ ] Space in A makes an ink puff and "Eep!" appear in B; mashing space sends at most one per 5 s. A bubble stream crosses between terminals within 3 minutes.
- [ ] `f`, `p`, space within 0.5 s: one capture shows fish, hearts and ink together, and each reaction lasts at least its solo length (3.0 / 2.6 / 3.4 s).
- [ ] `p` three times in 1 s: more hearts than one press and the blush lasts about 2 s longer. `p` 15 times in 2 s: no more hearts than 5 presses give, no new text about a limit, no crash.
- [ ] Solo and `--solo`: `--seed 42` captures over 30 s match a build from before this change when no keys are pressed; `--solo` in two panes never visits or sends.
- [ ] `--ascii` host with a guest has no non-ASCII output; `NO_COLOR=1` host with a guest has no color escapes.
- [ ] `--help` and README mention `v`, `--solo`, visits and stacking.
- [ ] Idle CPU ≤2% each with three running; test/clippy/fmt pass, with tests for the press cap, reaction layering and extension, send limits, visit start/end/recall, and neighbor loss.
- [ ] After the build, `cargo install --path .` is run so the `squid-pet` on PATH is the new one (`squid-pet --help` shows `v`).

## Amendments
- 2026-10-04 "Standard visits happen a bit too often. Also, if a squid has visited another or been visited, it shouldn't visit again for a little while. Currently, one squid visits and then the other squid visits immediately after" — timing answer: "20-30 minutes, 10 minute cooldown"
  - [ ] An idle squid at home decides on its own to visit every 20–30 min (random), not 60–120 s. Observe: two squids left alone for 15 min make no own visit; the timing is covered by a test.
    Replaces: requirement 4's "every 60–120 s", and the criterion "Left alone for 5 minutes, two squids make at least one visit without any key press".
  - [ ] After any visit ends, neither the guest nor the host starts a visit on its own for 10 min. Observe: after a `v` visit ends, the other squid does not visit right after (none within 10 min); covered by a test. `v` still sends a squid right away.
- 2026-10-04 "the squids' eyes look weird when I increase the size of the terminal too much"
  - [ ] Eyes grow with the squid: in a 300×90 window the eyes are in the same proportion to the head as at 120×40 (at 300×90 today each eye is one `●` cell on a head ~35 cells wide). Applies to hosts and guests. (user)
- 2026-10-04 "Pressing "visit" should override the cooldown. It's just the random visits that are not-user activated that should have the cooldown."
  - [ ] `--help` matches the new timing: it no longer says visits happen "about every minute or two"; it says 20–30 minutes (with the 10 min pause after a visit), like the README.
- 2026-10-05 "It still looks wrong ... It looks weird and droopy" (user's screenshot of a large window: each eye is a ragged dark-red blob sagging off the side of the head below the band, with a small white dot in its top corner)
  - [ ] In a large window (e.g. 300×90 or a maximized terminal) the eyes look like the 120×40 eyes scaled up: round and neat, sitting where they sit at 120×40, not sagging or bulging out past the side of the head, with a shine in proportion to the eye. Applies to hosts and guests. (user)
    Replaces: the 2026-10-04 eye criterion, which passed on cell counts but the user rejects how it looks.
