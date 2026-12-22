# The Slowpoke judged-loop run, from its own files

Answers: did the Slowpoke loop pass, what the round page said, which faults the judges named, how large the pet is in the judged sheets, why a result the user rejects was the kept best.

Read 2026-12-12, 11:10 PM ET, in `/home/jaxon/files/terminal-pet-slowpoke/plans/loop/`.

## A. The loop never passed

- `results.tsv` has 4 rows: round 0 kept 6d536af score 41 (1:55 PM ET); round 1 c1 c635fbc 46, c2 aa82896 50, c3 03bb08e 53, all discarded.
- `state.json`: kept best 6d536af at 41, marks FAIL FAIL FAIL (all three judges failed it). Round 2 c1 924b5f0 and c2 2b9fdeb have no score.
- No file under `plans/loop/` holds the word PASS. The kept best is the unchanged first attempt.
- Branches `loop/r1-c1..c3`, `loop/r2-c1`, `loop/r2-c2` exist; `/tmp/claude-1000/s/050360456010/scratchpad/r2c3-berry.patch` exists (2248 bytes).

## B. What the page said

- Header "Judged loop, round by round", then "Stopped at the time limit" in red, then "Kept best 6d536af, score 41 (lower is better, 0 passes). 1 round(s), 3 candidates, $6.10, 0.5 h of 2.0 h."
- Nothing says "passed". "Kept best" and "Kept result" are the only words a reader could take as approval.
- "0.5 h" counts judged time only; wall time was 7.12 h.
- 26 phone pictures (`plans/phone/01-slowpoke-page-p1..p26.png`); the kept sheets are on p2-p4, the official artwork starts at the foot of p4. On the phone the pet is about 85 px wide, a ninth of the picture.

## C. What the judges said about the kept best

- 47 majors claimed, 41 confirmed, 6 rejected, 62 minors. Confirmed majors: still 5, yawn 5, look 4, stretch 5, nap 7, space 7, treat 8.
- Parts named most often: eyes 15, head 7, snout 7, face 7, mouth 5, body and tail 5, tail 5.
- Repeated themes: a small head merged into a flat pink loaf; eyes on a cream patch with no jutting bill; a striped slit mouth; eyes vanish in yawn, nap and stretch; the treat drawn across the eye.
- 2 of 21 OVERALL lines still open "reads as Slowpoke".

## D. Size

- Each sheet is 1760x1046 px and holds 12 frames in a 3 by 4 grid at scale 0.6; a frame is 576 px wide (`scripts/pet_record.py:100-125`).
- The pet is about 15 rows by at most 37 columns, roughly 220x180 px in a 1760 px sheet. The references are 475x475 and 512x512 px.

## E. The anchors

- wrong-damaged scored 69, wrong-offsubject 140, both FAIL FAIL FAIL, against the baseline's 41 (`check.tsv`, 1:50 PM ET).
- No accepted (`ref-*`) anchor existed, and no anchor came from the user.

## F. Why a rejected result was the kept best

1. Never passed: true. The page showed the least-bad of four judged sets.
2. Judges miss the at-a-glance problem: mostly false. They named the merged head, the missing bill and the "pink loaf". But the score counts 41 equal majors, so the main shape problem weighs no more than a missing fang.
3. Size: partly (section D).
4. Description against pictures: partly. The references are sent as images (`judge-loop.py:516-520`), but the prompt says "Where the description and the reference material differ, the description decides".
5. Noise: strong. About ±10 on the total. The candidate aimed at the main fault (r1-c2, bigger head plus bill) scored 50, worse than 41; it bundled four changes, and one round cannot tell a gain from noise.

Capybara-loop practices for the same problem: calibrate against frames the user rejected; blind naming of the animal; one change per candidate; faults from two or more judges worked first; rejudge before trusting a score; many rounds (13 rounds and 36 sets there, 1 round here).

Researcher's recommendation: calibrate on the user's rejection and weight whole-silhouette faults more, because only a human-labelled anchor makes the judges fail this start.

## H. The user's critique of the kept sheets

Typed by the user on 2026-12-12, for their own later test of rejected anchors: "It simply doesn’t look like a slowpoke. It’s always in the same position, the eyes look weird, and i am generally unsettled by it". The user confirmed these words go to the judges alone, with none of the judges' themes added.

## G. Usage guard

- 2026-12-12, 11:11 PM ET: claude-config 23 of 30 launches, terminal-pet 17 of 30 (`~/.cache/claude-guard/<project>/2026-12-12.count`; cap at `usage_guard.py:34`).
