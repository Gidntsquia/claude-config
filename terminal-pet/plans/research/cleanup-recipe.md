# The earlier source cleanup (deadlock-street-brawl-mod, 2026-12-12 to 12-15) and how it carries to terminal-pet
Answers: what the earlier source code cleanup did step by step, which project it ran in, the user's words, the code judge's Wanted text and cost, how no-change was proven, how comments were removed and kept out, what carries to Rust.

Researched 2026-12-15 about 1:30 AM ET by reading `/home/jaxon/files/deadlock-street-brawl-mod` (plans, archive, WORKER_NOTES.md, git log) and `/home/jaxon/files/dsbh-wiki`.

## Which project
The cleanup ran in `/home/jaxon/files/deadlock-street-brawl-mod`, not in `deadlock-street-brawl-helper` (last commits there 2026-12-05 and 12-07, no cleanup). Commits d9555bf (Dec 12 11:42 PM ET) through 6ceb842 (Dec 14 11:39 PM) and 828fb96 (Dec 15 1:28 AM, CI). Wiki commit 90282d6 in `/home/jaxon/files/dsbh-wiki`.

## The three plans
1. `plans/archive/PLAN-2026-12-14-refactor-only-overhaul.md`: "a refactor-only overhaul so the source does not read as vibe coded, checked by counts and a code judge, with a yardstick that runs in under a minute" (eval: replan).
2. `plans/archive/PLAN-2026-12-14-finish-code-judge-loop.md`: "finish the code judge loop from round 8 with rounds that judge only what changed, and give the user a then-and-now page to check it" (eval: replan).
3. `plans/PLAN.md`: "remove every code comment, carry what the code cannot show into four wiki notes pages, and make a new comment fail the check" (eval: rerun worker, push).

## The user's words there
- Plan 1 first message: "we need to make the app feel not "vibe coded" since it won't be accepted by Gamebanana if it is. ... I want this round to be an in-depth overhaul of our code base ... I want to use the new LLM judge system we've created to check the source code for the tells of being "vibe coded." ... I want the mod to retain the exact functionality it has now ... this round should strictly be refactoring."
- Plan 1 answers: "Full overhaul (Recommended)"; proof: "Same calls on saved logs (Recommended), LLM judge passes the source, Tell counts hit zero, I read it and play a match"; "Remove probes, keep report lines (Recommended)"; "I want the worker in opus on medium, and I want the work to be split up sensibly across a few sessions all coordinated by the worker"; "4 in sequence, low for S1 and S4"; "Go until 10am tomorrow"; "Move to a dev-only file (Recommended)"; "Good. I want this justified by research though before it passes, though".
- Eval 1: "This looks decent. The rounds took far too long, though. I want to send back to the planner and finish the loop".
- Plan 2 answers: "Confirmed PASS, no cap"; "Yes, carry unchanged verdicts (Recommended)"; "Claims page doesn't work for me. It doesn't really give me useful info."; "Yes, a then-and-now page (Recommended)"; "5 logs a round, all 21 before PASS (Recommended)"; "4 hours of loop time (Recommended)".
- Eval 2: "Good. Now, I want all code comments removed. I heard a researcher say this gives better results for agent coding in general. Send back to the planner".
- Plan 3 answers: "All out, reasons to a notes file (Recommended)"; files: src, scripts, training scripts, tests; "Zero count, same code tokens (Recommended)"; "A failing check plus AGENTS.md (Recommended)"; notes: "let's summarize them as much as we can"; "A wiki page"; "Four pages, one per folder (Recommended)"; "Worker commits and pushes".
- Eval 3: "Works"; "I'll try it later"; "I want it pushed. Send to the worker".

## Steps in order
1. Research: 27 vibe-code tells with sources, a per-file audit with tell counts, module seams, how to prove no change, judge setup, session split.
2. Pins before any edit: a golden replay of every saved draft, a fixed-stamp bundle, 300 stored yardstick calls.
3. Four worker sessions in sequence (Opus; low, medium, low, medium):
   - S1: deleted dead and probe scripts; renamed every version-numbered file and identifier; rewrote comments to drop version, rule and plan tags; added lint rules with a per-file override ratchet; added a tells-count script.
   - S2: split the 2,078-line core file into 14 modules; old rules moved to a dev-only file; golden 0 different.
   - S3: scripts split so none is over 500 lines; dead exports deleted; AGENTS.md rewritten as layout plus a code policy.
   - S4: main file split into 9 modules with one state object; shipped probes removed; judge capture script; version bump.
4. Code judge loop: ran out of time at score 1; after a replan (carried verdicts for unchanged pieces, faster guard, then-and-now page) passed in round 11 at 5:13 PM ET Dec 14.
5. Comment removal (Dec 14, 8:36-11:48 PM ET): three prep commits for things comments hid, one removal-only commit (103 files, -1,650 lines), a check that fails on any comment, the AGENTS.md no-comments line, four Code-Notes wiki pages (608 entries, 949 lines) pushed.
6. Push to GitHub and CI green.

## The code judge
Mode judge. Wanted, word for word:

> Source code that a GameBanana manager would read as AI-assisted code a person cleaned up, not vibe code. In every file: comments give the reason (a constraint, a workaround, where a number comes from), and no comment repeats what the code below it says; no function, call, branch, parameter, switch or option leads nowhere: each serves a case this mod meets or a feature that was asked for; a helper, wrapper or constant used in one place stays inline unless its name explains something the inline code cannot; no two functions do the same job, and no helper redoes what another one already does; no failure is hidden: a caught error is not turned into a default, an empty result or silence when the caller needs to tell it apart; no null check or fallback guards a value the types or the code just above already guarantee; checks on what the game, Panorama or a log hands in stay; no debug scaffolding is left: guessed names, probe lists or logging from trial runs (the SBH log lines the report reads are not scaffolding); names say what a thing is in today's code and match across files; no name, header or comment carries a version, rule-set number or plan step that today's code does not use; a number's comment gives its reason in one line, not a history of tuning; each file reads in order, with related code together. A fault is major when a reviewer reading the file would point to it as a sign of AI output nobody cleaned up, as the section's managers did with leftover scaffolding and a stale version header. Following a line where it would make the code harder to follow is not a fault. Name the file and the line numbers and quote the line.

Capture: one neutral folder per module, lines numbered, each file at most 60,000 characters (28 pieces). Guard: check + golden diff + tells count + yardstick. Kept scores by round: 71, 52, 9, 6, 1, 0 (confirm found 2), 1, then PASS in round 11. Cost $269.89; the first run used 34.5 h of wall time, about 26 h of it idle over three usage-limit stops; about $25 and 12 launches a round. The comment-free code was not judged again.

## Comments in the end
All removed from every tracked file under `src/` and `scripts/`, tests and Python included. What code cannot show went to four wiki pages, format: an H1, a blockquote of up to 3 lines, `## Constraints`, then `## <repo path>` per file with bullets `` - `<file>` `<symbol>`: <fact> `` of at most 40 words. A script run by the check exits 1 on any comment. AGENTS.md line there:

> No comments in code: `npm run check` fails on any comment under `src/` or `scripts/`. What code cannot show (a reason, game or API behaviour, a crash, where a number comes from) goes in the Code-Notes page for its folder ... in the same change ... Read the page for a folder before changing its code.

> No version history, rule numbers or plan tags in identifiers or notes; that history is in git and the wiki.

Research there found no named researcher behind the "no comments helps agents" claim and mixed studies; the user went ahead.

## How no-change was proven there
Golden replay diff against a recording made before any edit; stored yardstick calls; for comment-only edits a fixed-stamp bundle compared with `cmp`; for the comment removal a script comparing every file's token kinds and texts ("102 files compared, 0 different files"); the full check at every step.

## What the user was unhappy with
"The rounds took far too long, though". "Claims page doesn't work for me." The code was 80 commits unpushed until he asked ("I want it pushed"). The first time limit was not in a format the loop tool parses. The first comment removal was reverted because the formatter reflowed a line. The wiki push also published 9 older unpushed wiki commits. Comments had hidden 6 unused exports from the tells regex.

## What carries to terminal-pet
- Unchanged: pin behaviour before any edit; one change per commit; delete dead and probe scripts; no version, round or plan tags in names or comments; split giant files; strip comments by a lexer, not a regex; kept facts to per-folder Code-Notes pages in `wiki/`; a check that fails on any comment plus one AGENTS.md line; push.
- Rust equivalents: golden replay = the squid golden test plus frame dumps at fixed seeds for every pet; token compare instead of a binary compare (rustc embeds file:line in panic messages); lint rules = `[lints.clippy]` in Cargo.toml (`too_many_lines`, `cognitive_complexity`, `too_many_arguments`, `excessive_nesting`, `allow_attributes_without_reason`), file length by script; dead code = rustc `dead_code` plus `unreachable_pub`; `src/capybara_frames.rs` is generated, so its comments change in `scripts/capy_parts.py` followed by a splice.
- Does not apply: GameBanana's rules, the vpk cap, the yardstick, the in-game match.
- AGENTS.md here is the same tell: 38 KB of round-by-round history.

## Shortest recipe
(1) audit by file and line; (2) pins before any edit; (3) delete dead code and unreachable scripts, rename anything named by version, round or plan; (4) split giant files and functions, pins at 0 differences each commit; (5) lint limits and a tells-count script in the check, with a ratchet that ends empty; (6) AGENTS.md as layout plus a short code policy; (7) optional code-judge loop; (8) strip every comment by lexer in a removal-only commit with a token-identity proof; (9) Code-Notes wiki pages, check fails on any comment, AGENTS.md line; (10) push code and wiki.

## What cost most last time
The judge loop (about $270, a full replan); an unparsable time limit; the rejected claims page; the reverted comment removal (run the formatter and the token check in a scratch copy first, and fix what comments hide in earlier commits); nothing pushed until asked.
