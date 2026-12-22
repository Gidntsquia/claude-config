# Store rules and posting (researched 2026-12-08, 4:37 PM ET)

No work on posting is in this round's plan; the user chose "GitHub releases only for now". This page is the answer to the two research asks.

## Is the mod allowed

- GameBanana Deadlock rule R-DL.824: mods "against the spirit of competitiveness" may be withheld or trashed at staff's discretion. An unfair advantage is one "users without the mod cannot possibly acquire". HUD visibility and accessibility mods are named as allowed. Banned examples: camp/crate respawn timers, "unspent souls in HUD", louder SFX on quiet abilities, skins seen through fog; the list "is incomplete". Source: `https://gamebanana.com/apiv11/Game/20948/Rules` (shown at https://gamebanana.com/games/rules/20948).
- R-DL.847 forbids AI-generated content on the submission page or in the mod ("vibe code" and UI changes are named), except AI-assisted coding that follows the site's AI policy. `gamebanana/ai-usage.md` says "Code/Logic: AI did most of the work" and "Submission Elements: AI did most of the work", which this rule forbids. `gamebanana/rules-checklist.md` still marks R-DL.847 "not confirmed".
- R-DL.839: at least 2 in-game screenshots (the repo's folder meets it).
- For: the same scores are public on deadlock-api.com, so the advantage is one others can acquire. Against: staff decide, and the "unspent souls in HUD" ban shows they refuse automated in-match information.
- Verdict: allowed with conditions, likely refused as drafted. A person must rewrite the submission text, the AI disclosure must be honest and fit R-DL.847, and the Deadlock section managers should be asked first.
- Comparable mods hosted in the HUD category (31713): "Mid and Bridge Buff Timer" (https://gamebanana.com/mods/606414), "Alternate Minimap Icons" (https://gamebanana.com/mods/664724), "Keyboard input overlay" (https://gamebanana.com/mods/615358). No draft-advice mod is listed. Trashed mods do not show, so removals cannot be ruled out.
- Deadlock Mod Manager takes no submissions of its own: its store browses GameBanana's catalogue through GameBanana's API. Its FAQ allows client-side mods "that don't affect gameplay balance or provide unfair advantages" and calls UI mods "generally safe". Sources: https://raw.githubusercontent.com/deadlock-mod-manager/deadlock-mod-manager/main/README.md, https://docs.deadlockmods.app/using-mod-manager/faq
- Unverified: Valve's position on addons, VAC and Panorama script mods. No official statement found; one third-party guide cites an unconfirmed June 2026 ban blamed on a third-party overlay.
- Unverified: site-wide GameBanana rules (account requirements, file size limits, screenshot size, license field, approval queue and wait). https://gamebanana.com/rules renders by JavaScript and returned no text.

## Steps before posting

Files that can be prepared in the repo:
1. Record R-DL.824 and R-DL.847 in `gamebanana/rules-checklist.md`.
2. State the human authorship honestly in `gamebanana/ai-usage.md`.
3. Rewrite `title.txt` and `description.txt` by hand.
4. Choose a license and name the vpk number.
5. Build the zip and at least 2 real screenshots.

Only the account holder can:
6. Make a GameBanana account.
7. Ask the Deadlock section managers whether draft advice is allowed under R-DL.824, before uploading.
8. Submit under HUD with the AI Usage module filled in.
9. Wait for approval.
10. Confirm it appears in Deadlock Mod Manager.
