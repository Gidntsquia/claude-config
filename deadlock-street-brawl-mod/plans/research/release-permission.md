# Release permission: GameBanana Deadlock rules and who to ask

Answers: Is an AI-coded draft-advice mod allowed on GameBanana Deadlock? Exact text of R-DL.847 (AI) and R-DL.824 (unfair advantage), the section managers, how to contact them before upload, what happens on a rule break, which upload drafts are out of date.

Checked 2026-12-12, 8:35 to 8:36 PM ET, by the researcher (GameBanana API calls named per heading).

## Site AI policy (wiki 2175)

Source: https://gamebanana.com/wikis/2175 (`/apiv11/Wiki/2175/ProfilePage`), last changed 2026-11-11.

- AI-written code is allowed. "AI Generated & Assisted Code Addendum": "AI may be used to assist with the creation, modification, debugging, or organization of code", including "Writing individual lines, functions, or entire blocks of code".
- Limit: "The code exceptions do not exempt submissions from the Human Contribution Requirement: regardless of how extensively AI is used in programming, the project must still demonstrate meaningful human creative involvement."
- "it must never serve as the sole contributor"; "Submissions created entirely through artificial intelligence, without any meaningful human creative contribution, are prohibited and will be removed."
- The disclosure must name the tool (the wiki's example: "ChatGPT or Claude assisted in development").
- AI Usage module (https://gamebanana.com/blogs/22155, about 2026-09-25): "You must now specify whether and how much AI was used to create submissions." Staff plan "profile notices & warnings, list filters and points/likes/featuring eligibility systems associated with AI usage". The blog itself allows or forbids nothing.

## R-DL.847, the Deadlock section's AI rule

Source: https://gamebanana.com/games/rules/20948#GameRule.847 (`/apiv11/Game/20948/Rules`), last changed 2026-11-20.

> Submissions containing AI-generated content either in the submission page or the submission itself (renders, screenshots, UI changes, textures, models, materials, voice clips, music, requests, vibe code, etc.) are strictly forbidden with the sole exception of AI assisted coding, which requires them to follow the site rules. This rule will only affect content going forward...

Fix instructions: "Remove AI generated content from your submission as well as submission page. Properly disclose AI assisted code in your submission page as written in the Site Rules [wikis/2175#H1_13]."

- "vibe code" is on the banned list and "AI assisted coding" is the one exception. Where AI-written code that a human designed and tested falls is not defined. It is the staff's call.
- "UI changes" is on the banned list too; the mod is a UI change whose code is AI-written.
- "submission page" is covered: an AI-written title or description breaks the rule.
- Section welcome text: "we do not allow AI generated/modified assets in our section due to a community poll" (https://gamebanana.com/polls/5006).

## R-DL.824, the unfair advantage rule

Source: https://gamebanana.com/games/rules/20948#GameRule.824, last changed 2026-10-04.

> Mods that go against the spirit of competitiveness, may be withheld or even trashed at staff's discretion. Mods that can be considered unsportsmanlike are mods that give a deliberate unfair advantage that users without the mod cannot possibly acquire.

- Allowed: "mods that edit existing parts of the HUD to be more visible and/or recognizable, or mods that aid with impairments".
- Banned: "Camp/Crate Respawn Timers, Skins with intention to increase visibility, Louder/Extended SFX on quiet abilities, Unspent souls in HUD, Skins visible through veils/fog", and "this list is incomplete. Even if your submission does not feature any of the above, it might still be taken down."
- Draft or advice mods are not named. Fix instructions: "Remove content that is considered unsportsmanlike".
- Site rule R.31 (cheats) covers cheat software and anti-cheat bypass only; R.13 gives admins discretion where no rule covers a case. https://gamebanana.com/rules

## Other Deadlock section rules

R-DL.825 licenses and consent; R-DL.829 characters treated as minors; R-DL.839 at least 2 in-game screenshots; R-DL.859 no LGBTQ+ censoring; R-DL.865 skin quality; R-DL.872 "submissions containing executables are required to be open-source or require staff members to have access to the code base".

## Who decides and how to reach them

Deadlock section managers (all "senior", clearance "DL Manager"; `_aManagers` of `/apiv11/Game/20948/ProfilePage`):

- robin, https://gamebanana.com/members/185753 (since 2025-09)
- TheLastFriendly, https://gamebanana.com/members/4514086 (since 2026-03)
- ShockHub, https://gamebanana.com/members/4472936 (since 2026-03)
- Mekura, https://gamebanana.com/members/5745347 (since 2026-10)

Routes, ranked by the researcher:

1. Deadlock GB Community Discord, https://discord.gg/CaNPxMQeFN (730 members, invite does not expire, lands in #welcome). The section's welcome text: "We have a dedicated server for the GB Deadlock community! Feel free to join if you have any questions or simply wish to annoy the GMs!" Needs a Discord account. No response time stated.
2. A GameBanana private message to one manager (Mekura or robin). Leaves a written record on the site.
3. A private submission with staff access, so staff see the real thing. Private submissions are "fully hidden everywhere" (blog 22155) and R-DL.872's fix allows one that "may be private with staff member access". The section also has WiPs, https://gamebanana.com/wips/games/20948.
4. The Deadlock Questions section, https://gamebanana.com/questions/games/20948 (78 questions, several recent ones with 0 replies).

Unverified: a support ticket form, whether a new account can PM a manager, any response time. Two web searches found nothing ("GameBanana support ticket contact staff withheld submission how to unwithhold"; "gamebanana.com/support tickets ... private messages new account requirement").

## What happens on a rule break

A withhold with a chance to fix, or trashing. Site R.34: "Any submission that violates our AI Generated Content Policy will be trashed or withheld pending correction"; "If your submission violates the Prohibitions section of that policy, it cannot be fixed and will be trashed." R.36 "Manual Review Required". No account strike is named for content rules; only R.13 mentions "user discipline". https://gamebanana.com/rules

## Upload drafts that are out of date

- `gamebanana/rules-checklist.md` marks R-DL.847 "not confirmed"; it is confirmed. Its table cites only wiki 2175 and misses R-DL.847, R-DL.824 and the code addendum.
- `gamebanana/ai-usage.md` has "Submission Elements: AI did most of the work". R-DL.847 forbids AI-generated content on the submission page, so the title and description have to be the user's own writing.
- `plans/research/store-rules.md` still holds on R-DL.824, R-DL.847, R-DL.839 and the HUD category.

## Precedent on GameBanana's Deadlock section

Checked 8:36 PM ET (`/apiv11/Mod/<id>/ProfilePage`, `/apiv11/Util/Search/Results?_idGameRow=20948`). All live, with no moderator notice:

- ItemBuddy, https://gamebanana.com/mods/748898, 2026-11-30, HUD: "uses public match stats to suggest up to three items based on who you're playing, who you're up against, and how far into the match you are". The closest match to this mod.
- AutoUpgradeSkill, https://gamebanana.com/mods/729058, 2026-10-17: "Spends your ability points automatically, in the ability order of the build you have selected".
- Builds+, https://gamebanana.com/mods/736782, 2026-11-05: build browser with rank and popularity data.
- Urn Spawn Tracker, https://gamebanana.com/mods/681762, 2026-05-30.
- Smart Cooldown Tracker, https://gamebanana.com/mods/654373, 2026-02-19: own cooldowns.
- Mid and Bridge Buff Timer, https://gamebanana.com/mods/606414, 2025-07-12: live although R-DL.824 names respawn timers.

Withheld: "Liberty — Ultimate Timers & HUD Tools", https://gamebanana.com/mods/727319, on hardhold since 2026-10-29 under R.13 and R-DL.847. Mekura's notes: "1) ai disclosure ... the code on the other hand looks ai assisted ... state what the ai was used for" and "2) tracking ... pings goatcounter.com on every game launch and sends your rank tier". The timers were not cited. Trashed mods do not show through the API, so no cheat removal could be found.

`plans/research/store-rules.md` and the older `mod-feasibility.md` say no advice mod is listed; that is out of date.

## Valve, Deadlock Mod Manager and the other communities

- Valve has published no mod policy for Deadlock (GameRiv, 2026-03-01, https://gameriv.com/deadlock-players-split-over-camp-timer-and-enemy-resource-mods-giving-unfair-advantages/ ; Divine Skins wiki, updated 2026-12-11, https://wiki.divineskins.gg/en/docs/deadlock/getting-started/stay-safe). No confirmed ban for a UI or HUD mod was found. Unverified: any statement from Valve staff (two web searches returned nothing from Valve); a second-hand claim that Valve told a camp-timer mod's makers "no" (vortexgaming.io/en/postdetail/687060, page not opened).
- Deadlock Mod Manager FAQ, https://docs.deadlockmods.app/using-mod-manager/faq : "Deadlock currently allows client-side modifications that don't affect gameplay balance or provide unfair advantages"; "Cosmetic mods (skins, UI changes) are generally safe". No rules of its own; it lists what GameBanana lists. Contact: Discord https://discord.gg/WbFNt8CCr8 or an issue at https://github.com/deadlock-mod-manager/deadlock-mod-manager (maintainer Stormix).
- Deadlock Modding Discord: https://discord.gg/P2PCCtYt2B (from https://deadlockmodding.pages.dev/). Unverified: who runs it and whether it has a rules or "is this allowed" channel (needs joining).
- "Deadlock Community" Discord (about 350k members, tied to r/DeadlockTheGame and deadlock.wiki) has a "Community Modding" channel. Invite URL unverified.
- deadlock-api.com states no terms, licence or redistribution rules; "fully open source", free hourly dumps, "not endorsed by Valve". Contact: Discord https://discord.gg/pqWQfTPQJu, https://github.com/deadlock-api/. Unverified: licence files in its repos.

## Whose answer matters, in order

1. GameBanana's Deadlock managers: the only ruling that can block the listing.
2. Deadlock Modding Discord: a quick informal reading from peers.
3. Deadlock Mod Manager: mirrors GameBanana; a courtesy note.
4. Valve: answers no such questions; a forum post is a record, not a ruling.

## Which features look like an unfair advantage

Other games' tests: Riot bans apps "Drawing conclusions for you during gameplay" and "Exposing information that's intentionally obfuscated" (https://support.riotgames.com/en-us/riot/events/third-party-applications). Valve patched Dota 2 in 2023 to stop Overwolf pulling match history in the pick stage (https://esports.gg/news/dota-2/dota-2-update-kills-third-party-applications-including-overwolf).

Most to least likely to be called an advantage:

1. The single "take this" mark and the re-roll call: a conclusion drawn for the player during the match.
2. The ability-point marks: low, AutoUpgradeSkill goes further and is live.
3. Use of enemy heroes: low, the scoreboard shows them and ItemBuddy does the same.

Changes that commonly make such tools acceptable: scores and letters only, with the take mark and re-roll call a toggle; only what the HUD shows, said plainly; no telemetry or network calls; honest AI disclosure. GameBanana has withheld for AI disclosure and tracking, not for advice.

## What to ask the managers

Two questions in one message: does "AI-written code that a human designed and tested" count as allowed "AI assisted coding" or as banned "vibe code", and does draft advice built from public data pass R-DL.824. Ask for the answer in writing and keep a screenshot.

Points that speak to the rules' own tests: per-category disclosure naming Claude Code; all images are real match frames; the mod shows only what the HUD already shows that player, and the same scores are public (R-DL.824's "cannot possibly acquire"); the source is public (R-DL.872).

## Upload steps and form rules (second pass, 8:57 to 8:58 PM ET)

- Screenshots: R-DL.839, "At least 2 in-game screenshots of your mod are required ... renders ... should be in addition to the in-game screenshots, not instead of". No maximum stated; ItemBuddy has 8 images.
- "Mods" wiki 2058 (`/apiv11/Wiki/2058/ProfilePage`, changed 2026-07-14): the title must summarise the mod ("Generic titles such as 'My mod' are not acceptable"); right category; credits "should include the names of anyone involved"; the archive holds "only ... files required", not corrupted or password-protected; "do not use the Mods section if your work is still in a work in progress state". Breaking these: "withheld or trashed at staff's discretion".
- Edit form tabs (wiki 2317): "Main, Ownership, Media, Technical, Development, Settings and Admin". Files go under Media. "YOU ARE REQUIRED TO HAVE AT LEAST ONE ACTIVE, VISIBLE ARCHIVE" or the mod is withheld. No update post only to announce a release, or for a hotfix within 12 hours.
- Record fields seen on ItemBuddy (`/apiv11/Mod/748898/ProfilePage`): `_bIsPrivate`, `_sInitialVisibility` ("show"), `_sLicense` (MIT), `_sVersion`, `_sDescription` (a one-line summary). Its one file is a 787,613-byte zip.
- New account (FAQ, wiki 1890, changed 2026-11-23): a registered account with a confirmed email can post submissions and send private messages; no age or point threshold is named. Help: support@gamebanana.com, the site Discord, and the report button (opens a ticket form).
- Withheld mod: "Simply request a review on the withhold page of the submission and a staff member will review your submission". "Do NOT re-submit content that has been withheld or trashed by a staff member (unless granted permission)"; re-uploading a trashed mod "risk[s] being gagged".
- Deadlock Mod Manager reads GameBanana's catalog, WiPs included (its README: "Browse the GameBanana catalog of mods, sounds, maps, and WIPs"), so a WiP is not private.
- Discord: "Deadlock GB Community", "Official server for the Deadlock GameBanana section", 730 members, onboarding with prompts, needs a Discord account with a verified email older than 5 minutes.
- Unverified (the form needs a login; `/apiv11/Mod/FormData`, `Mod/Add`, `Mod/Form` return 404): title length, image types, whether a GIF can be first, upload size limit, where the AI Usage module sits, the visibility control's label, how staff access to a private mod is granted, whether staff review a private mod, the text of R.36 and review times, Mod Manager's sync delay and zip layout rules.

## Best order of steps

1. Run the pre-upload check below.
2. Ask in the Deadlock GB Community Discord with screenshots, the source link and the AI disclosure; offer a private mod with staff access. A no costs nothing on the site.
3. Upload privately only when asked or after a yes; then switch it public.

Avoid WiP (for unfinished work, and Mod Manager lists it) and avoid a public upload fixed on withhold (the withhold is public, the mod may not be re-uploaded, a trash cannot be fixed).

## Pre-upload check (the usual withhold reasons)

- 2 or more real in-game frames (R-DL.839)
- page text in the uploader's own words, no AI text or images (R-DL.847)
- AI Usage module filled per category, naming Claude Code (wiki 2175; Liberty was withheld for this)
- credits complete (R.23), source link (R-DL.872)
- a specific title, the HUD category, one vpk in the zip and nothing else, one active visible archive (wikis 2058, 2317)
- no network calls or tracking (Liberty)
- R-DL.824 answered by the managers

## What the managers mean by "vibe code" (third pass, 8:57 to 9:01 PM ET)

Source: https://gamebanana.com/polls/5006 (`/apiv11/Poll/5006/ProfilePage`, `/Posts`, `/Post/13623454/Posts`).

- Poll text (Deadlock staff, 2026-06): "with a very limited exception for AI assisted coding (note: vibe coding does not fall under AI assisted coding and would be deleted as per the new rule)".
- The poll's draft clause, "have used AI for assistance only (ex. assisting with checks to ensure what was written will function as intended), must disclose this as the top of their submission page in bold and underlined text...", was not adopted; R-DL.847 points to wiki 2175 instead.
- TheLastFriendly (DL Manager), 2026-06-10: "If you are incapable of cleaning up the code that an AI spit out, with unnecessary functions, calls, etc. that lead nowhere, it would very easily be detected as vibe coded. ... We're expecting honesty from people, and in many cases a github repo has Claude as a contributor or people simply talk about using it. ... the impact of a singular CSS is much less than a whole tool being created with it. ... if someone harasses you for using AI assistance after having declared it on your submission, we will deal with that person".
- Mekura's full Liberty note (mod 727319, still withheld, no public reply from the author): "1) ai disclosure — you flagged moderate ai for art, but the preview images are plain layout graphics and a game render, no ai there. the code on the other hand looks ai assisted (debug scaffolding left in the release like the 40+ guessed parry class names in liberty_unit.vts, header still says v1.0 at 3.5, zero todos). if it was a misclick just fix the category, otherwise state what the ai was used for (code, texts, images). 2) tracking — the mod pings goatcounter.com on every game launch and sends your rank tier after ranked matches, on by default, nothing about it in the listing. either remove it or write in the description what is collected, where it goes and that its on by default. opt-in would be better".
- So the test both managers applied is the state of the code and the honesty of the disclosure, not who typed it. No manager has written that design notes or test matches count as evidence.

## AI Usage module levels

Four display levels: "None", "Minor", "Moderate", "Major"; "N/A" is hidden (the site's Profile.js). The form's long wording and category names show only on the logged-in form. A guest cannot read any mod's declared levels (`_aAiUsage` is null in the API), so what ItemBuddy, AutoUpgradeSkill and Builds+ declared is unverified; look while logged in.

## Live Deadlock mods that disclose AI-written code

- Deadlock Chat Mod, 733556, 2026-10-29: "The code was written with help from OpenAI Codex / ChatGPT and Anthropic Claude." and "The screenshots are real Deadlock captures (I only added a title and an arrow), no AI-generated images."
- Vertical Healthbars REDUX, 741416, 2026-11-16, and Deadlock Threat Icons, 732214, 2026-10-25: "AI disclosure: the code of this mod was written with AI assistance, specifically Claude by Anthropic." and "It has no AI-generated images, audio or other assets, every image and texture is Deadlock's own."
- moDL+, 732624, 2026-10-26: "the code for this mod, including the text in its menu, was created using AI — Claude by Anthropic"; "does not contain any AI-generated images or audio."
- Remember Party Lane Preference, 735153, 2026-11-01, links GitHub: "I built this mod in collaboration with Claude Opus 5.5 (Anthropic), an AI coding assistant."
- Party Check, 740903, 2026-11-15: "ChatGPT / OpenAI Codex was used to generate and revise the mod's code from user-provided requirements" and "AI assistance in code and submission text was substantial."
- BiggerIdleMap, 731543, 2026-10-24, links GitHub: "Written with the assistance of Anthropic's Claude Opus 5."
- Deadlock Lane Adviser, 714945, 2026-09-07: "ChatGPT was used to assist with writing, debugging and refactoring portions of the Panorama JavaScript code."
- AutoUpgradeSkill, 729058: credits "Claude.: Developer"; dev notes "Fork of Build Auto-Level by SkyAxe (CC0), extended with Claude Code."
- ItemBuddy, 748898: one-sentence description, no AI wording, no repo link, 8 images, category "Items HUD". A user (not a manager) commented 2026-12-03: "you cant use ai for anything other than code, please edit the submission to remove ai elements".
- Builds+, 736782: no AI wording; credits deadlock-api.com.

The Deadlock Questions section holds no "is this allowed" thread on R-DL.824 or R-DL.847 (100 questions checked). No other mod withheld under R-DL.847 for code was found; withheld mods cannot be listed.

## What passed and what failed

Passed: a description that names the tool, says what the AI did (the code), and says the images, audio and texts are not AI; two passing pages say "created using AI" and "substantial". Failed (Liberty): a declared level that did not match reality (art marked, the AI was in the code), no statement of what the AI was used for, undisclosed tracking, and leftover scaffolding in the shipped code as the evidence.

Practice that follows: Code/Logic set honestly high, the other categories None; name Claude Code; real screenshots, said so; list every network call (this mod makes none); shipped source clean of dead scaffolding and stale headers; a public repo with history; one line in the uploader's own words on what he designed and tested.
