# The code judge's standard from the mod and what of it carries to terminal-pet (2026-12-15)
Answers: where the code judge loop's standard lives, what a Judged loop section must hold, which Wanted and prompt phrases are mod-specific, the Wanted text adapted for comment-free Rust, which anchors to use, what a repeat costs.

Researched 2026-12-15 1:57 AM ET; nothing changed, no judge started.

## The skill
- `/home/jaxon/.claude/skills/judge-loop/SKILL.md` (58 lines; source `/home/jaxon/files/claude-config/skills/judge-loop`), script `scripts/judge-loop.py`.
- Judge mode requires `Wanted:`, `Capture:` (writes into `$LOOP_OUT`; each subfolder is one piece), `Guard:`, `Time limit:`. `References:` is optional. `Rejected: <path> | <words>` and `Accepted: <path> | <words>` are copied by `check` to `anchors/wrong-person-<n>` and `ref-person-<n>`, and judges get the words verbatim.
- `Time limit:` adds up every `<number><d|h|m>` on the line (`6h`, `90m`); text with no match is refused. The clock starts at `baseline`.
- `check` stops when there is no `wrong-*` anchor; it passes when all 3 judges fail every `wrong-*` and no major is confirmed on any `ref-*`; it freezes both prompts by hash. A score of 0 is a PASS only after the same files and the anchors are judged a second time.
- The skill cuts every captured file silently at 60,000 characters (`TEXT_LIMIT`, judge-loop.py:48), so Capture must split long files itself.
- Carried verdicts for unchanged pieces are not in the skill: they were the mod's own wrapper, `/home/jaxon/files/deadlock-street-brawl-mod/plans/loop/judge.py` (186 lines; a piece is keyed by folder name and carried when its files are byte-identical to the kept best's; it hard-codes the mod's plan path, a 4h addition and `game_open()`).
- Each judge is Opus at medium effort, capped at $6; a round starts 12 sessions.

## The mod's standard at its PASS
- Prompts: `/home/jaxon/files/deadlock-street-brawl-mod/plans/loop/judge_prompt.txt` (45 lines, sha256 prefix 7e79dcb7e0654792) and `filter_prompt.txt` (39 lines, f6557f640c6bd1b9).
- Wanted: `/home/jaxon/files/deadlock-street-brawl-mod/plans/archive/PLAN-2026-12-14-refactor-only-overhaul.md:86-97` (quoted in `plans/research/cleanup-recipe.md`). PASS: 5872b4b, round 11, 2026-12-14 5:13 PM ET.
- Anchors in `plans/loop/anchors/` (not committed): `ref-valve` (Valve JS, 554 lines), `ref-imba` (dota_imba JS, 1,133 lines), `wrong-head` (the pre-cleanup core.ts in two pieces), `wrong-planted` (a cleaned module with three planted tells), `wrong-offsubject` (a 12-line bread recipe).
- Capture there read `src/draft/*.ts` only (scripts and tests left out), one folder per module, numbered lines.
- No project-independent code standard exists anywhere else on disk (searched `~/.claude`, claude-config, planner-building, worker-building, evaluator-building, loop-trial, every project's AGENTS.md and plans). The standard lives only in the mod's `plans/loop/` and that archived plan.
- The comment-free code was never judged. The locked texts penalise code without comments in three places (Wanted "comments give the reason", "a number's comment gives its reason", judge_prompt:11 "how much commenting").

## Mod-specific phrases
Wanted: "a GameBanana manager"; "this mod"; "the game, Panorama or a log"; "(the SBH log lines the report reads are not scaffolding)"; "as the section's managers did"; and, for comment-free code, the two comment clauses and "header or comment".
Prompts: judge_prompt:10 and filter:12 "for the same game's UI scripting"; :11 "commenting,"; :24 example "plates.ts:41-43"; :25 and filter:25 "probe code that tries a list of guessed names or dumps panels to find out how the game works" and the comment habits; :31 and filter:24,26 "the game's script API or the data the game hands in". The `|` of the FAULT format collides with Rust and Python `||`/`|`.

## Wanted text adapted for terminal-pet (every other line word for word)

> Source code that a reviewer would read as AI-assisted code a person cleaned up, not vibe code. In every file: the code carries no comments, by the owner's rule: names and structure say what the code does, and a reason the code cannot show (a constraint, a workaround, where a number comes from) is kept outside the code, so a missing comment is not a fault; no function, call, branch, parameter, switch or option leads nowhere: each serves a case this program meets or a feature that was asked for; a helper, wrapper or constant used in one place stays inline unless its name explains something the inline code cannot; no two functions do the same job, and no helper redoes what another one already does; no failure is hidden: a caught error is not turned into a default, an empty result or silence when the caller needs to tell it apart; no null check or fallback guards a value the types or the code just above already guarantee; checks on what the terminal, a file, a socket or the user hands in stay; no debug scaffolding is left: guessed names, probe lists or logging from trial runs; names say what a thing is in today's code and match across files; no name carries a version, round, rule-set number or plan step that today's code does not use; a number's name says what it is, not a history of tuning; each file reads in order, with related code together. A fault is major when a reviewer reading the file would point to it as a sign of AI output nobody cleaned up, such as leftover scaffolding and a stale version header. Following a line where it would make the code harder to follow is not a fault. Name the file and the line numbers and quote the line.

## Prompt changes
judge_prompt:10 / filter:12: "code people wrote by hand for a terminal program in the same language"; :11 drops "commenting,"; :24 example "pet.rs:41-43"; :25 / filter:25: "probe or dump code left from trial runs" and "a name carrying a version, round or plan step" in place of the comment habits; :31 / filter:24,26: "the language, the terminal library or the data a terminal, file or socket hands in".

## Anchors for terminal-pet
- `wrong-offsubject/notes/bread.md` reusable as it is.
- wrong-head: today's `src/capybara.rs` at a6f9ed0 (1,861 lines, 66,552 bytes) in 2 numbered pieces.
- wrong-planted: a cleaned, comment-free small module (`src/stats.rs` after cleanup) with three planted tells: a round-named const, a one-use renaming helper, an `Err(_) => default` swallow.
- The JS references are the wrong kind for Rust; a possible Rust reference is fdehau/tui-rs `examples/demo/ui.rs` and `app.rs` (MIT, hand-written), comments stripped.
- No Python reference found: leave Python out of Capture, as the mod left its scripts out.

## Size and cost of a repeat
- Today's src/*.rs without `capybara_frames.rs`: 17,543 lines, 612,834 bytes, 22 pieces at 60,000 characters. Tracked Python: 13 files, 7,694 lines, 17 more pieces. Non-test Rust only: about 16-18 pieces, fewer after the splits.
- A full judging about $5-6; check with anchors $8-15; baseline about $6; carried rounds $4-10 each; confirm pass about $12. With 6-8 rounds: about $70-120.
- About 25 minutes a round; 4-5 h active; 6-10 h of wall time with usage-limit waits.
- Guard: `bash scripts/check.sh`, then the all-pets pin compared with `cmp` against a file saved before any edit, plus `dump_frames` and `dump_panel` with `diff -r`; under 1 minute.
- Recommended: Rust only, tests left out, carried verdicts from round 1, `Time limit: 8h`, stop at the first confirmed 0.
