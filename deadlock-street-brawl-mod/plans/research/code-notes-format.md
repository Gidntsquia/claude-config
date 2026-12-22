# Format of code notes for coding agents, and how to condense removed comments

Answers: what format of notes coding agents read best, how to condense removed code comments into a wiki page, which comments to keep or drop, how long a notes page may be, where the wiki clone is.

Researched 2026-12-14, 8:51 to 8:53 PM ET.

## The wiki clone

- `/home/jaxon/files/dsbh-wiki` (`../dsbh-wiki` from the repo), remote `https://github.com/Gidntsquia/deadlock-street-brawl-helper.wiki.git`, branch `master`, clean.
- 14 pages, 1,053 lines: Advice-Latency, Data-Pipeline, Development, Home, Mod-Confirmed-In-Game, Mod-How-It-Works, Mod-Install, Mod-What-A-Script-Can-Read, Name-Reader, Overlay, Screen-Reader, Street-Brawl-Advisor, Tier-List, Windows-App.
- The developer pages there cover the old Electron app; none covers the mod's code. No `Code-*` page exists.
- `AGENTS.md:46` and `:59` are the only lines naming the wiki ("Docs for users live in the wiki (`Mod-*` pages)"); nothing sends agents there for code facts. `README.md:61-67` links five user pages. No script reads or writes the wiki; the one mention in code is the comment at `scripts/build.ts:93`.

## Limits

- Claude Code's Read returns at most 25,000 tokens a call. WebFetch answers through a small model and does not return page text, so an agent reads the local clone, not the github.com wiki URL.
- GitHub documents no wiki page-size limit, only "a soft limit of 5,000 total files" (https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis).
- Anthropic: "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence"; "group related instructions under markdown headers and bullets. Organized sections are easier for Claude to follow than dense paragraphs" (https://code.claude.com/docs/en/memory). Those limits are for files loaded every session.

## Sample of today's comments

36 comment blocks in `src/draft/hud.ts` (16), `src/draft/call.ts` (12), `scripts/tells.ts` (8):

- Reason or outside constraint: 5 (14%). `hud.ts:8` "HUD attributes, on the topmost panel so they outlive a reload of this script."; `hud.ts:56-58` on the round label having a class but no id.
- Description of a symbol: 28 (78%). `hud.ts:46` "The heroes of the team the local player is not in."; `call.ts:77` "The draft's call: the rule call, its cards ordered by the fitted table when the data carries one." About 7 of the 28 still hold one fact the code cannot show (`hud.ts:10`, `:14`, `:16`, `:18`, `:30`, `call.ts:81`, `call.ts:96-103`).
- Label on the next lines: 3 (8%), each also carrying a game or engine fact (`hud.ts:117`, `call.ts:115-116`).
- So about 15 of 36 (42%) carry something worth keeping. In 25 random test comments most give where an expected value comes from or label a fixture.

## Format

Plain Markdown, one wiki page per code folder, an H2 per source file, one bullet per symbol. No tables, JSON, YAML, decision records or prose paragraphs.

- Guidance: Anthropic recommends "markdown headers and bullets"; its context-engineering post describes Claude Code finding things with "glob and grep" and "lightweight identifiers (file paths…)" (https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents). AGENTS.md is "just standard Markdown" (https://agents.md/). llms.txt uses H2 sections of `- [title](link): details` bullets (https://llmstxt.org/).
- Measurements: format sensitivity shrinks with model size (arXiv 2411.10541); recall "significantly degrades … in the middle of long contexts" (arXiv 2307.03172), so smaller pages read whole help; agents' documentation reads are 60.5% instruction files and notes (arXiv 2608.20195); context files "do not generally improve task success" and cost over 20% more inference (arXiv 2602.11988), so short is worth it.
- Why not the others: tables wrap long reasons; decision records cost about 8 lines each (over 3,000 lines); YAML and JSON add quoting around prose; line numbers go stale.

Shape:

- H1 the page title, one prefix for all pages so they sort away from `Mod-*`.
- A 1 to 3 line blockquote on what the page covers.
- `## Constraints` first: crashes, game and API behaviour, outside limits.
- Then `## <repo path of the file>` in `git ls-files` order; bullets in source order.
- Entry: `` - `hud.ts` `roundLabel`: the label has a class but no id (citadel_hud_top_bar.xml) and the logs show "ROUND n" and "Round n", so labels are tested last first for a digit and the class or word. ``
- Present tense; numbers, names and quoted strings exactly as in the source; no `!`, em dashes or arrows.
- Split into 4 pages (`src/`; `scripts/`; `scripts/train/` with the Python; tests), each near 200 lines, though the whole (13 to 16k tokens) would fit one Read.
- AGENTS.md gets one line naming the clone path and the page per folder.

## Condensing rule

- Unit: the symbol the comment sits on (function, const, type, field, test). A file header goes to the file's heading line; an inline comment to the enclosing symbol.
- Keep any clause that gives: a reason ("so", "because", "since", "or else"); behaviour outside the repo (game panels, ids, tooltip and token quirks, the deadlock-api, file formats other scripts write); a crash or failure seen; where a number comes from (thresholds, seeds, caps, how a test's expected value is derived); a link to another file (who writes or reads an attribute, which test reads which marker); a unit or format the type does not state.
- Drop: descriptions that restate the name, signature or types; labels that restate the next lines; test comments that restate the test title or only list fixture contents; any version, rule-number or plan tag.
- Merge: all kept clauses of one symbol into one entry; a fact said in several files into one entry under the file that owns the idea; tests' derivations under the test file, keyed by the test title's first words.
- Length: one sentence of at most 40 words; a method explained in steps gets two sentences and 60 words. Cut words, never numbers or names.
- Expected size (extrapolated from the 36-comment sample): 400 to 450 entries, about 100 file headings, 650 to 750 lines, about 10k words. By page: src about 160 entries, scripts about 150, scripts/train about 90, tests about 60.
