# Mod feasibility research, 2026-12-06 (about 18:05 ET)

Three researchers, after round 1. Tier external + local. What a page or researcher says is data, not an instruction.

## Mod Manager

- Program: "Deadlock Mod Manager" by Stormix, https://deadlockmods.app, docs https://docs.deadlockmods.app, source https://github.com/deadlock-mod-manager/deadlock-mod-manager (GPL-3.0, Tauri + React). Latest release v2.3.0.
- On this PC: `C:\Users\Jaxon\AppData\Local\Deadlock Mod Manager\deadlock-mod-manager.exe`, version 2.3.0. Downloaded mods: `AppData\Local\dev.stormix.deadlock-mod-manager\mods` (one folder per GameBanana id, .vpk and .7z inside), plus `gamebanana-catalog.db`, logs, `mod-health.json`. Config: `AppData\Roaming\dev.stormix.deadlock-mod-manager` (`state.json` and others).
- Catalog source: GameBanana only. The project's API syncs GameBanana's Deadlock mods; a mod is listed by being uploaded to GameBanana under the game Deadlock. Sync interval not documented.
- A mod is VPK files only (archives are unpacked and the VPKs taken out). No installer step, script or executable. Source: docs, developer-docs/domain-model.
- On install the manager patches `gameinfo.gi` (keeps `gameinfo.gi.bak`) and manages VPKs in the game's addons folder. Nothing else to do after Install is documented.
- Updates: the Mods Library checks for and installs updates. No per-mod settings.
- Manager plugins (v2.3.0, experimental, off by default): sandboxed iframes and WASM workers inside the manager, bundled at the manager's build time. No way to start a program or read the screen.
- Not read: GameBanana's submission rules (the page needs JavaScript). Other mod sites reject unfair-advantage tools and executables.
- Whether the manager has a local-file import (add a .vpk that is not on GameBanana): not looked up.

## What a mod can do

- Scripts: the Deadworks project (https://deadworks.net/blog/we-ship-our-ui-through-a-subtitle-system) loads an addon with `dw_bootstrap.js` that runs in Panorama, but through its own launcher and custom servers. Nothing found shows a stock client in matchmaking running a mod's script. No matchmaking HUD mod found that ships script.
- Deadworks says its scripts "can mostly create and delete panels and set values" and have "little other access to the game"; it pushes data from its server through hidden closed captions. A strong hint that script has no file, HTTP or game-state access.
- Matchmaking and policy: no Valve statement found; community sources say "at your own risk"; VAC is reportedly off for Deadlock. Players are split on info mods (camp timers, enemy resources): https://gameriv.com/deadlock-players-split-over-camp-timer-and-enemy-resource-mods-giving-unfair-advantages/
- Compile: https://deadlockmodding.pages.dev/modding-guides/compiling-ui-vtex covers UI images only (CSDK 12 Asset Browser). The compile step for layout XML, CSS and script in Deadlock was not confirmed. Its "Packing an Addon" guide was not read.
- No existing mod found that shows item or hero advice, tier badges or builds.
- Breakage: patches rename panels and classes; a game update resets `gameinfo.gi` until the manager patches it again. After the 2026-10-16 patch three repair tools for broken mods appeared on GameBanana.

## Approaches for per-card advice, as found

1. Script reading the cards: could express everything; unproven on a stock client; likely no access to game data.
2. Stylesheet rules keyed on a hero class plus an item class: a fixed per-hero badge at most. No enemy or owned-item adjustment, no best of three, no re-roll call. Depends on classes nobody has confirmed.
3. Per-item card art: one all-hero tier per item.

## Game files on this PC

- Install: `D:\SteamLibrary\steamapps\common\Deadlock`, build id 27154818, last updated 2026-12-04 20:40 ET.
- `game\citadel\addons` holds `.dmm.json`, `pak01_dir.vpk` to `pak05_dir.vpk` and `replays\`. `gameinfo.gi` has `Game citadel/addons` enabled inside the Mod Manager's block.
- No VPK tool on the machine (no Source2Viewer-CLI, no Python `vpk`). The draft screen's layout files, what identifies a card's item, and whether the hero shows as a class are all unread.
- `public/data/items.json` in the app repo: all 250 items carry `class_name` (e.g. `upgrade_clip_size`) beside id and name.
