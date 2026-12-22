# What the two earlier code cleanups teach this one
Answers: what the user said about clean, vibe-coded and human-looking code, comments and code judges; what the judged loops on source code cost; which way of judging beautiful code worked; the cleanup recipe in order for Python and Bash.

Found 2026-12-19, 12:32 ET, by a researcher reading `/home/jaxon/files/deadlock-street-brawl-mod` (the mod) and `/home/jaxon/files/terminal-pet`. M = the mod's `plans/archive/`, T = terminal-pet's `plans/`.

## The user's own words, oldest first

- Dec 12-14, M `PLAN-2026-12-14-refactor-only-overhaul.md`: "we need to make the app feel not "vibe coded"", "review best practices for coding, investigate how other people make AI-written code less "vibe-codey" including what the tells are of being vibe coded, and what Anthropic says on the matter", "this round should strictly be refactoring". Proof he picked: "Same calls on saved logs (Recommended), LLM judge passes the source, Tell counts hit zero, I read it and play a match".
- Dec 14, M `EVAL-2026-12-14-refactor-only-overhaul.md`: "This looks decent. The rounds took far too long, though."
- Dec 14, M `PLAN-2026-12-14-finish-code-judge-loop.md`: "Claims page doesn't work for me. It doesn't really give me useful info."; "Yes, a then-and-now page (Recommended)".
- Dec 14, M `EVAL-2026-12-14-finish-code-judge-loop.md`: "Good. Now, I want all code comments removed. I heard a researcher say this gives better results for agent coding in general."
- Dec 15, T `PLAN.md`: "Same frames, all 4 pets (Recommended), Counts hit zero"; "Split by seam, no number"; "Few, reasons only"; "I want you to research best practices for coding. I want it to look human made in general"; "No pilot".
- Dec 15, M `PLAN-2026-12-15-0-5-16-more-mature-mod.md`: "The code base doesn't feel human written still. It looks poorly designed and overly complex. The file names don't feel sensible and the organization isn't quite right yet."; "Do what most aligns with other people. I'm not partial to our current set up at all".
- Dec 16, M `PLAN-2026-12-16-0520-prerelease-then-0521.md`: "Fresh reader, then my read (Recommended)"; "A few reason comments (Recommended)". The eval of that plan: "Works".

## Comments: from none to few

He asked for every comment out in the mod on Dec 14 (103 files, 1,650 lines fewer), then changed it twice: "Few, reasons only" in terminal-pet on Dec 15 and "A few reason comments" in the mod on Dec 16. The last word is few comments, reasons only, no history.

## What the judged loops on source code cost

| Project | Rounds | Candidates | Hours | Cost | End | His words |
|---|---|---|---|---|---|---|
| mod, Dec 13-14 | 11 | 33 | 36.4 | $269.89 | confirmed PASS | "decent", then next day "doesn't feel human written still" |
| terminal-pet, Dec 15 | 4 | 12 | 7.2 | $160.58 | time limit | "Works" (on 60 lines of one file) |

- The mod's judge saw each module alone, never names, layout, scripts, tests or commits, which is what he then complained about.
- A score of 0 often failed on a second judging.
- Limits: a file is cut at 60,000 characters without a warning; a full round is about 27-33 min of judging and $24-38; this repo is 27,116 lines and 1,425,059 characters outside tests, about $44 for one set of 3 judges, over the $6 cap of a session.

## Which way of deciding "beautiful" worked

The fresh reader (a new session with a fixed list of faults and 3 planted faults) followed by a one-page tour he reads: one use, mod, Dec 16. The reader found all 3 plants and 13 real items; 8 were fixed, 5 stood with reasons; he said "Works" and it shipped, with no later code complaint on file. Tool counts are a floor: they were at zero when he complained on Dec 15. The claims page was rejected; a then-and-now page got "Good".

## What went wrong before

- Waiting: the rounds "took far too long".
- Big files split without planning the layout first gave poor names (`step.ts`, `draw.ts`), redone later.
- "Loop round N candidate K" commit subjects became a tell of their own.
- The first comment removal was reverted because the formatter reflowed a line: format and comment removal go in separate commits.
- 80 commits sat unpushed until he asked; a wiki push published 9 older commits with it.
- No broken behaviour is recorded: saved outputs matched in both projects.

## The recipe, in order, for this repo

1. Audit the faults by file and line.
2. Save the behaviour first: `test/run`, `./install.sh --check`, recorded outputs of the main scripts (in `plans/`, not as new tests).
3. Delete dead code and one-use helpers.
4. Decide layout and names for the whole repo, then split the giant files by responsibility.
5. Merge duplicates, one job a function, no fallbacks for cases that cannot happen.
6. Run the formatter, then cut comments to the few that give a reason, in separate commits each proven by comparing syntax trees or tokens.
7. Put the counts and linters into the check; shorten AGENTS.md to commands and rules.
8. Fresh reader, fixes, tour, push.

Only for a mod: GameBanana rules, size cap, replay of saved drafts. Only for Rust: clippy table, frame compare.
