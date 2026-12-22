# Simulating Street Brawl with the real game and bots

Answers: can Deadlock run Street Brawl bot matches for simulation, is there a dedicated or headless server, can time be sped up, can bot items be set, where is the round result read, how good are the bots, what would it cost, what did OpenAI Five and dotaservice need.

Researched Dec 15, 11:20 to 11:23 PM ET, without starting the game. Game root `/mnt/d/SteamLibrary/steamapps/common/Deadlock` (`scripts/paths.ts:10`). String dumps: `/tmp/claude-1000/s/831614529206/scratchpad/server.txt`, `/tmp/claude-1000/s/831614529206/scratchpad/client.txt`, `/tmp/claude-1000/s/831614529206/scratchpad/engine.txt`. No tracked file changed.

## Bots exist in Street Brawl

- Play > Bots has `CitadelStartBotMatch( true, k_ECitadelGameMode_StreetBrawl, k_ECitadelBotDifficulty_Easy|Medium|Hard )` (`extracted/panorama/layout/citadel_db_page_play_bots.xml:65,75,85`); the private-lobby popup has `CitadelBotsPrivateSelected( k_ECitadelGameMode_StreetBrawl, … )` (`popups/citadel_popup_private_bots.xml:36-44`).
- client.dll: `CitadelStartStreetBrawlBotMatch`, difficulties Easy, Medium, Hard, Nightmare, Guided.
- https://deadlock.wiki/Bot_Match (11:22 PM ET): bot matches exist for Street Brawl, single player and co-op. No bot for 10 heroes: Doorman, Drifter, Graves, Lash, Mina, Mirage, Pocket, Sinclair, Venator, Victor.
- server.dll convars: `citadel_bot_purchase_random_draft_option`, `citadel_brawl_hero_roster` (and `_banned`, `_preferred`, `_random`, `_high_priority`), `citadel_street_brawl_round_time_override`, `citadel_street_brawl_match_length_override`, `citadel_street_brawl_advance_state`, `citadel_street_brawl_reset`, `citadel_street_brawl_test_drafts`, `citadel_item_draft_force_draw`, `citadel_item_draft_force_all_rares`. The first name suggests bots take draft cards at random; the name is the only evidence.

## Server and speed

- No separate server binary: `game/bin/win64` holds `deadlock.exe` and `vconsole2.exe`.
- The client starts a local dedicated-server child for solo bot matches: `"%s" -dedicated -novalveds -vconport 29002 +map %s -port %u -condebug -con_logfile %s -citadel_local_lobby %s -citadel_local_report_port %u`; convars `citadel_bot_match_host_locally`, `_hide_console`, `_listen_server`. `cfg/citadel_local_botmatch.cfg` sets `citadel_server_all_players_disconnected_grace_period_s 20`.
- Community guides start a server with `deadlock.exe -dedicated -insecure -condebug -allow_no_lobby_connect +map dl_midtown` (https://deadlockmodding.pages.dev/dedicated-server-hosting). Deadworks (C# server plugins) does not support Linux.
- Valve's `cfg/citadel_botmatch_test.cfg` sets `host_timescale 3` with bot convars; `citadel_botmatch_tick_rate_override` exists.
- Unverified: a `-nographics` or `-headless` switch; a bot-only match with no client connected; whether `host_timescale` works in a Street Brawl bot match, how far, and whether it needs `sv_cheats`.

## Setting items, reading results

- server.dll commands: `giveitem %s` (with an imbue slot 0-3), `giveap`, `givereroll`, `giveallupgrades`, `citadel_bot_give_all_bots_all_items`, `citadel_bot_spend_random_ap`, `citadel_bot_purchase_random_upgrades`, `citadel_bot_use_random_abilities`, `citadel_hero_testing_*`, `citadel_allow_duplicate_heroes`.
- Unverified: whether `giveitem` can target a chosen bot (no string takes a target), whether a bot follows a build, how to set a bot's hero.
- The 30 saved console logs name no winner or round result outside the mod's own `SBH` lines. The result lives in network variables (`m_iTeamAmberScore`, `m_iTeamSapphireScore`, `m_iRound` on `CStreetBrawlController`). The local server's own log was not examined.

## Bot quality

- Only anecdotes: a forum thread calls the bots "erratic, artificial"; the wiki says bots buy anywhere and get passive souls. Nothing measures their item or ability use.

## Cost

- A real 5-round match is about 17 min (`scoring-0-5-8.md:39`): about 4 matches an hour per instance, about 12 if timescale 3 holds.
- A 2-point win gap at 2 SE needs 10,000 matches (about 2,500 instance-hours, about 830 at timescale 3); a 5-point gap needs 1,600 matches (about 400, or 130).
- Unverified: memory per instance and instances per PC (needs the game running).

## Terms

- Valve has published no mod policy for Deadlock (`release-permission.md:90`); nothing addresses automated local bot matches.
- Unverified: the Steam Subscriber Agreement's automation clause from Valve's own page (a third-party summary scopes it to the marketplace); VAC's scope on local or `-insecure` servers.

## Precedents

- OpenAI Five (arXiv 1912.06680): Dota 2 through Valve's bot API, 17 of 117 heroes, agents that learned to play well.
- dotaservice (https://github.com/TimZaman/DotaService): gRPC and Docker around Dota 2's bot API, many instances.
- Both rested on an official bot-scripting API and competent learned bots. Deadlock has neither in public; its bots are rule-driven. No project was found that used bot-vs-bot matches to answer item questions for human play; no Deadlock project runs automated bot matches.

## The chain, link by link

- Bots in Street Brawl: yes. No human needed: unknown (first unknown link). Items settable per bot: partly. Result readable: in game state, not in a log line found so far. Speed-up: likely 3 times. Heroes: 34 of 44.

## Smallest in-game tests (need the user's permission to start the game)

1. Street Brawl bot match Easy, console `sv_cheats 1; host_timescale 3`: does the clock run faster. About 5 min.
2. Same match: `giveitem <item>`, `citadel_bot_give_all_bots_all_items 1`, `giveap`. About 3 min.
3. `status`; look for a `deadlock.exe -dedicated` child and its `-con_logfile`; grep it at match end for score lines. About 20 min.
4. Spectator-style settings: does a match finish with no human. About 20 min.

## The pass's conclusion

Unproven until the tests run, and costly even if every link holds: each item comparison is hundreds to thousands of instance-hours, and bot results show item value under bot play only, with no source linking them to human win rates.
