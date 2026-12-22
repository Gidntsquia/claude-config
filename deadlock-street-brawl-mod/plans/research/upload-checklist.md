# Your checklist: asking the GameBanana Deadlock managers and uploading

Answers: What steps does the mod's author take himself to get a written yes from the GameBanana Deadlock managers and upload the mod? Order, who to ask, facts to bring, AI Usage levels, what to do on a withhold.

These are steps and facts, with no wording to post. Every word the managers or the page will carry is yours. Sources and quotes are in `plans/research/release-permission.md` under the heading named in each step.

## Before you ask

1. Wait for the 0.5.14 build (re-roll box fixed, dead code out, README and wiki updated). Install it and play one Street Brawl match so the screenshots are of the build you will show.
2. Take at least 2 in-game screenshots yourself and pick them yourself: the draft with plates, a hover box, the re-roll plate. Real frames only. (R-DL.839; "Upload steps and form rules")
3. Make a GameBanana account and confirm its email. Have a Discord account with a verified email.
4. Read R-DL.847 and R-DL.824 once in full: https://gamebanana.com/games/rules/20948

## Ask the managers

5. Join the Deadlock GB Community Discord: https://discord.gg/CaNPxMQeFN . It has onboarding prompts; find where questions to the GMs go. The managers are robin, TheLastFriendly, ShockHub and Mekura. ("Who decides and how to reach them")
6. Write your question yourself. The two things only they can answer:
   - AI: Claude Code wrote nearly all the code, and you designed it, tested it in matches and decided what it does. Does that count as "AI assisted coding" or as "vibe code" under R-DL.847? ("What the managers mean by vibe code")
   - Fairness: does draft advice on the Street Brawl draft screen pass R-DL.824?
7. Facts to bring, in your own words:
   - Your own fairness points: it does not give you any better items, it helps you pick like the pros do, which anyone with enough skill can do; Street Brawl is more a for-fun mode; it lets you play a character you have never played without knowing the right items and ability order yet.
   - What it reads: your hero, the enemy heroes, the card names, the round and your owned items, all from the game's own HUD. No network calls, nothing sent anywhere. (Mekura withheld Liberty partly for undisclosed tracking.)
   - The source link: https://github.com/Gidntsquia/deadlock-street-brawl-helper
   - Your screenshots and the GIF.
   - ItemBuddy (https://gamebanana.com/mods/748898), live since 2026-11-30 with item advice from public stats and the enemy team, as the comparison. ("Precedent")
   - An offer to upload it as a private submission with staff access so they can inspect the vpk first.
8. Say the AI part plainly. Live mods in this section say "created using AI" and "substantial" and passed; Liberty was withheld for a disclosure that did not match the code, not for a high level. ("What passed and what failed")
9. Ask for the answer in writing and screenshot it. Done is a written yes from one of the four managers on both points.
10. No answer after 3 days (my default, not a stated response time): send the same question as a GameBanana private message to Mekura (https://gamebanana.com/members/5745347) or robin (https://gamebanana.com/members/185753).

## If they say yes

11. Write the page yourself: title (specific, not generic), one-line summary, description. Facts a description in this section usually carries: what you see, install steps, the `pak06_dir.vpk` rename note, English client only, what it can clash with, credits (Claude Code with its link, deadlock-api.com), the source link, and one or two lines of AI disclosure that name the tool, say it wrote the code, and say the images are real captures. ("Live Deadlock mods that disclose AI-written code" has eight examples to read, not copy.)
12. Fill the AI Usage module to match reality. The levels are None, Minor, Moderate, Major, N/A:
    - Code/Logic: Major.
    - Art/Visuals: None. Audio: N/A.
    - Submission Elements: None, since you wrote the page and picked the images.
    - Concept/Planning/Design: your call between Minor and Moderate; the idea and decisions are yours and Claude Code proposed plans you approved.
13. Category: HUD (https://gamebanana.com/mods/cats/31713; ItemBuddy sits in "Items HUD", so look for that subcategory on the form). File: `dist/sb-helper-<version>.zip`, one vpk and nothing else. Credits module filled. License set.
14. Upload private first if the managers asked to inspect it, then switch it public; else upload public. Not as a WiP: Deadlock Mod Manager lists WiPs.
15. Not known until you see the form (it needs a login): title length limit, whether a GIF can be the first image, the visibility control's name, how staff access to a private mod is granted. Ask in the Discord if the form does not make it plain.
16. Deadlock Mod Manager lists what GameBanana lists; nothing to submit there. A heads-up in its Discord (https://discord.gg/WbFNt8CCr8) is optional.

## If it is withheld, or they say no

17. Withheld: fix what the notice names, then request a review on the withhold page. Never upload it again as a new mod; re-uploading withheld or trashed content risks a gag. ("What happens on a rule break", "Upload steps and form rules")
18. A no on fairness: ask which feature is the problem. The take mark and the re-roll call are the likeliest; the ability marks and the use of enemy heroes are the least likely. ("Which features look like an unfair advantage") Bring the answer back and it becomes the next plan.
19. A no on AI: ask what would make it "AI assisted coding" in their eyes. That answer is the next plan too. The GitHub releases stay available either way.
