# Judge loop on the draft advice: what the script does with this repo's files, and what a judge needs to see (0.5.17)

Answers: how judge-loop.py treats an old plans/loop run, which files judges get, what the rejected example page holds, what a captured draft must show for a tool-less judge, which earlier loop practices apply.

Researcher pass of 2026-12-16, about 11:51 AM ET. Read-only; `git status --porcelain` clean before and after. Script: `~/.claude/skills/judge-loop/scripts/judge-loop.py`.

## The old run in plans/loop

`state.json` holds a finished number-mode run (passed dd68f5c, -5.32). `check` does not refuse it; `baseline` returns the old `passed:` line and starts no judge. For a clean judge-mode start move away `state.json`, `results.tsv`, `checked.json`, `page.html`, `round-0` to `round-4` and any `history.md`. The old `loop/r*-c*` branches are reset by `checkout -B` (lines 779-824, 898-956).

## What a judge is given

Every file of a set. Pictures (png, jpg, jpeg, gif, webp) as images; every other file, `.html` included, as raw text cut at 60,000 characters. A file that is not UTF-8 fails Capture or check. No cap on file count. A session stops at $6 or 40 turns (lines 48-54, 338-347, 391-403).

Top-level files of `$LOOP_OUT` are one piece and each subfolder one more; a piece is one more turn in the same 3 judge sessions and the second pass. The score is the confirmed majors summed over pieces and judges (lines 350-369, 608-617, 689-694).

Capture runs on the candidate branch `loop/rN-cK`; baseline's on HEAD. Guard runs only on the lowest-scoring candidate. `npm run check` took 58 s on Dec 15 (`check-information-per-minute.md`).

## The rejected page

`report/examples-0517/` holds 46 files: `draft-01..10` png and html (Solomon, Victor, Shiv), `infernus-kelvin-01..10` png and html, two joined pictures, three joined pages (`index.html` is a copy of `infernus-kelvin.html`). A `Rejected:` line naming the folder would hand judges all of it, the off-subject Solomon, Victor and Shiv pages included. A folder with only the Infernus and Kelvin files is needed.

Examples 1 to 5 are Infernus rounds 1 to 5 from `logs/console-2026-12-08-2005.log` (7:04 to 7:38 PM ET). Examples 6 to 10 are Kelvin rounds 1 to 5 from high-elo replays: match 153752259 (6, 8, 9, 10) and 154184716 (7).

Each `draft-NN.html` was written by `drawOne` (`scripts/report/boxes-page.ts:117`); the joining and the PNGs came from a scratch script that is gone (`plans/WORKER_NOTES.md:46-66`). The Kelvin sets were drawn from `build/train/drafts-new.jsonl.gz`.

## Drafts not on the page

The logs hold no Kelvin draft. Infernus has about 147 logged choices in three logs (99, 12, 36); about 142 are not on the page.

## What a captured draft should show

The rejected page shows name, letter, sign, Enhanced, the three hover values, the re-roll box and the action taken. It has no cost, tier, kept share or margin. Item descriptions in `vendor/app/public/data/items.json` are empty; tier, cost, slot and properties are there. No repo function gives strong players' kept share; only scratch scripts of `user-calls-evidence-0517.md` did.

Recommended: one plain-text file per draft. Per card: name, Enhanced, tier, cost, slot, the three values, kept share with its count. Per draft: the call, its margin over the runner-up, the re-roll box, what the player did. Text is read exactly and costs less than pictures.

## Practices that apply

- The person's rejected set is a frozen wrong anchor (`loop-proof.md` A; `judge-loop-human-input.md` K).
- The named calls as a test Guard runs, since they settle the stated calls exactly (`user-calls-evidence-0517.md` Answer B).
- Guard is `npm run check`; golden and yardstick stay out because they trip on every changed call (`check-information-per-minute.md`).
- Show the person sets the judges never saw (`agreement-loop-design.md`, Five design rules).
- The capture states what the player did and how far the call's card is from the runner-up, so a judge can tell a close second from a clear miss.
