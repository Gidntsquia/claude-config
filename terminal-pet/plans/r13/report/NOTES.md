# Notes

## Length

long — 4 quantities

- the kept set's score from the baseline through each kept round to the PASS — {ladder_drop}
- how many of the 36 candidates were kept against discarded — {n_keep} {n_discard}
- the sitting animations' confirmed majors, baseline against the passing set — {sit_base_mean} {sit_kept_mean}
- how far a score moves between draws of judges on near-identical frames — {r10_spread}

## Visuals

| section | block or none | why |
|---|---|---|
| 🧮 Did the capybara's score fall at every kept step? | ::bars | one quantity (kept score) across six kept sets |
| 🔀 How many of the loop's tries did it keep? | ::split | the candidates broken into kept and discarded |
| ✅ Did the sitting animation stop drawing majors? | ::table | two sets across three draws and a mean |
| 🔭 How far does one set's score move between draws? | ::bars | one quantity across round 10's three candidates |

## Openings

fit: moment — fit — round 12 candidate 1 (ad8895e) at 1:38 AM ET on 12 December, its score {pass_score}, its coat-only change (results.tsv, round-12/cand-1/result.json)
fit: log-line — fit — JUDGE_LOG.md ends `PASS | round 12.1 | ad8895e | …`, but the line holds only the loop's verdict, no score and no change to the capybara
fit: break — no-fit — the only stops (the usage guard before round 8, the usage limit in rounds 5 and 9) belong to the harness, not the capybara, and carry no exit code
fit: expected-vs-got — no-fit — no study file states an expected score for the capybara; the 8 hours in ASK.md is a clock
fit: person — no-fit — ASK.md has no time, and the README only says the owner lifted the launch cap
pick: moment — the only form whose detail is the capybara itself (the time, the commit, the coat change, the score); it beat log-line because that line is the loop's verdict with no figure of the capybara in it, and it repeats the ledger's last form for that reason
runner-up: log-line — its one line is the verdict, and the capybara's score and change are not in it
runner-up: expected-vs-got — no file states an expected score to set against the measured one

Candidate first sentences (moment):

1. "At [[1:38 AM]] Eastern on 12 December the capybara from round [[12]]'s first candidate (ad8895e) came back from its three judges with {pass_score}, and the judge log marked it PASS." — kept
2. "The capybara passed at last." — struck: 1 (four words, no figure), 3
3. "Here is the capybara that passed, round 12's first candidate." — struck: 2
4. "At [[1:38 AM]] the capybara, not the loop, passed with {pass_score}." — struck: 6
5. "It was a pivotal moment when the capybara scored {pass_score} at [[1:38 AM]]." — struck: 8, 9
6. "At [[1:38 AM]] the capybara scored {pass_score}: PASS." — struck: 21
7. "Round [[12]]'s capybara, a golden tan, a new coat and a clean sheet, scored {pass_score}." — struck: 7
8. "ad8895e scored {pass_score} at [[1:38 AM]] and the capybara passed." — struck: 4
9. "At [[1:38 AM]] three judges looked at the capybara from round [[12]]'s first candidate (ad8895e), and the second pass agreed with {pass_score} of their claims." — kept, but "agreed with 0 majors of their claims" reads clumsily
10. "The capybara really did pass at [[1:38 AM]] with {pass_score}." — struck: 20

Picked 1: it puts the time, the unit, the score and the log's verdict in one sentence that names the capybara first, and 9's figure reads badly with its unit.

## Focus

| heading | clause | focus (checker) | action taken |
|---|---|---|---|
| 🧮 Did the capybara's score fall at every kept step? | not actually be improving the capybara with each step | advances | kept |
| 🔀 How many of the loop's tries did it keep? | it seems now to be in a loop | advances | kept |
| ✅ Did the sitting animation stop drawing majors? | the sitting animation is still weirdly contorted | advances | kept, posture sentence added (checker finding 0) |
| 🔭 How far does one set's score move between draws? | to figure this out themselves | advances | kept |

## Self-review

| before | after | tell |
|---|---|---|
| sb/sk keys with unit "majors" printed "1 majors" | unit "" and "major"/"majors" typed in prose | doubled unit, grammar |
| "about eleven hours" | "{pass_hours}" from README.md | figure typed in prose |
| "five changes that stayed" | "{n_keep} changes that stayed" | figure typed in prose |
| "the launch cap you had given it" | "the launch cap you lifted" | grammar |
| "the lowest of three draws is often a lucky one" | "can be a lucky one" | hedge-free claim the data does not hold |
| caption "Seated, situp and getup majors per draw" | "Sitting majors per draw" | 3 rule of three |
| caption "Every judged candidate" | "What happened to each candidate change" | fragment |
| quote with "…" between the two remarks | two `>` lines, no ellipsis | ellipsis |
| "kept scores, keeps and discards" in sources | "every candidate's row" | 3 rule of three |
| "(scores, keeps and posture)" | "(every candidate's row)" | 3 rule of three |
| "found no front leg at all" | "found no front leg" | emphasis filler |
| "which differ only in the seated forelegs" | "each a change to the seated pose alone" | claim re-derived from results.tsv params (all SEAT_*) |
| "a change to the legs the capybara shows as it rolls onto its back" | "a change to the legs in the roll" | claim narrowed to the target and fault columns |
| "one longer, thinner foreleg at the front of the chest" | "still slimmer forelegs drawn together" | claim re-derived from SEAT_FORE_R and SEAT_FAR |
| "the one place you come into these files is the launch cap" | "the README records one step of yours in the run" | claim the data cannot back ("the one place") |
| ending paragraph of nine lines | split in two | paragraph length |
| "Over {n_draws} draws a side" (unit "") | "Over {n_draws} a side" (unit "draws") | n shown as a figure with its unit |
| "over {n_base} of the judges … over {n_kept}" | "a draw (n = {n_base}) … (n = {n_kept})" | card1: the But paragraph must state n |
| "The run stalled once, after round [[7]]" | "The search for a fix stalled three times." plus the two usage-limit judgings | claim re-derived from README (rounds 5 and 9 judged twice) |
| "The PASS came {pass_hours} after the baseline" | "It stopped at the PASS, {pass_hours} after the baseline" | claim matched to README's wording (the run's stop) |

## Checker

| loop | key or claim | severity | right or wrong | what changed in the report | status |
|---|---|---|---|---|---|
| 1 | posture failures left out | high | right: posture_failures is 18 on the baseline and on ad8895e, and README defines it as the seated spine and the hip in situp/getup | one sentence in the sitting section with {posture_pass} and {posture_base}; row removed from outline Left out | fixed |
| 1 | sit_kept_mean, "sits nearly clean" | high | right: the baseline's draw 1 had 1 sitting major, its draws run 1 to 6, the kept set's 0 to 1, and posture is unchanged | answer, sitting section and ending now say "the sitting fix is unproven" | fixed |
| 1 | recap promises "sits nearly clean" | high | right | recap rewritten (outline.md and the tail of these notes); the thread was already changed by the row above | fixed |
| 1 | TITLE / ANSWER placeholders | medium | right at read time | title and answer written in step 4 | fixed |
| 1 | r10_spread, "differ only in the seated forelegs" | low | right: c2 also moves SEAT_HOCK, c3 SEAT_THROAT, all SEAT_* | "each a change to the seated pose alone" | fixed |
| 1 | checker line still `::checker off` | low | right | filled after the second read | fixed |
| 1 | focus 🧮 | medium | advances | none | fixed |
| 1 | focus 🔀 | medium | advances | none | fixed |
| 1 | focus ✅ | medium | advances | posture sentence added | fixed |
| 1 | focus 🔭 | medium | advances | none | fixed |

| 2 | The run stalled once, after round 7 at about 8:18 PM | high | right: README says both hit the account's usage limit and were judged again (4:33 PM to 7:01 PM, 11:05 PM to 12:12 AM ET) | the 🔀 paragraph now says the search stalled three times and names both | fixed |
| 2 | pass_hours, "the PASS came 11.5 hours after" | low | right: 14:16 to 01:38 ET is 11 h 22 min, and README's 11.5 is when the run stopped | "It stopped at the PASS, {pass_hours} after the baseline", README's own claim | fixed |
| 2 | gap, no spread beside the means | low | wrong for this place: the answer holds to one or two sentences, and the spreads (baseline {base_d3} to {base_score}, passing set {kept_spread}) are settled in 🔭 | none | rejected: the spreads sit in 🔭, where they settle, the answer stays two sentences |
| 2 | focus, four sections | medium | all advance, no recap finding | none | fixed |

Raised counts the claim findings of both reads (6 then 3), not the per-section focus entries. tokens=1212005 seconds=167 loops=2 (checker_usage.py from 2026-12-12T07:15:04Z, which counts the cold call and both reads).

You asked whether the round-13 loop made the capybara better at every step and fixed the sitting animation without you. Three draws of judges a side put the passing set {gap} under the baseline, but only five rounds of twelve kept anything, the PASS failed both times the same frames were judged again, and the sitting frames' fall from {sit_base_mean} to {sit_kept_mean} a draw sits inside the baseline's own swing while the posture check fails {posture_pass} lines as before. The ending will say the capybara is better, the loop did not improve it with each step, the sitting fix is unproven, and the PASS was one good draw of three.
