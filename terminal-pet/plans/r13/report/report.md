# A better capybara and a lucky pass

> it seems now to be in a loop and not actually be improving the capybara with each step.
> the sitting animation is still weirdly contorted. My main focus is getting the worker/judge loop to figure this out themselves and fix it without my input
~ you, two remarks from the planner session quoted in `plans/PLAN.md`, December 2026

At [[1:38 AM]] Eastern on [[12 December]] the capybara from round [[12]]'s first candidate (ad8895e) came back from its three judges with {pass_score}, and the judge log marked it PASS. Like every change that night, it was one of three built from the kept set and judged once.

A major is a fault a judge rates as serious, and it counts only if a second pass agrees. The judges had claimed {pass_raw}, and the second pass threw out every one. The change itself was the coat, from a reddish brown to a golden tan.

But when fresh judges read the coat change's frames again at [[2:00 AM]] and [[2:08 AM]], the second pass kept {kept_d2} and then {kept_d3}, and both draws failed. The baseline the loop started from (64aee25) averaged {base_mean} a draw (n = {n_base}), and the passing set {kept_mean} (n = {n_kept}).

---

Over {n_draws} a side the passing set sits {gap} under the baseline, so the loop's changes did make the capybara better. It did not improve with each step, and its sitting fix is unproven. The PASS was one good draw, and the same frames failed the next two.

## 🧮 Did the capybara's score fall at every kept step?

The capybara's kept score fell with every change the loop kept, by {ladder_drop} in all. The bars show the kept set's score after each keep.

::bars base_score k_r1 k_r5 k_r9 k_r10 pass_score | hi=pass_score | labels=baseline round_1 round_5 round_9 round_10 round_12 | cap=Kept score after each keep, one draw each

That line can only go down. A change joins it only by scoring below the kept best, so the fall of {ladder_drop} is a stack of single draws, each beating one draw of the set before it.

The first step came at [[2:40 PM]] on [[11 December]], a change to the legs in the roll (1925c64). The last came at [[1:38 AM]] with no change but the coat.

## 🔀 How many of the loop's tries did it keep?

The loop threw away far more than it kept, and in most rounds no change survived. The bar splits the candidates by what happened to them.

::split n_cands | n_keep n_discard | labels=kept discarded | cap=What happened to each candidate change

The {n_keep} changes that stayed came from rounds [[1]], [[5]], [[9]], [[10]] and [[12]], and the other {n_discard} went in the bin. Round [[11]]'s best change (31354d2), a lighter coat with the grazing head sunk into the grass, scored {r11_c1} and lost to the {k_r10} it had to beat.

The search for a fix stalled three times. The account's usage limit cut off the first judging of rounds [[5]] and [[9]], and both were judged again later. After round [[7]], at about [[8:18 PM]], the usage guard refused round [[8]], and the run went on only because you lifted the launch cap until [[8 AM]].

It stopped at the PASS, {pass_hours} after the baseline and past the {ask_hours} after which you said you would come back to the planner.

## ✅ Did the sitting animation stop drawing majors?

The sitting animation drew fewer majors after the loop's changes, but the fix is unproven, because the fall sits inside the baseline's own swing between draws. The table lists the sitting majors draw by draw.

::table set | first | second | third | mean ;; baseline | {sb1} | {sb2} | {sb3} | {sit_base_mean} ;; passing set | {sk1} | {sk2} | {sk3} | {sit_kept_mean} | cap=Sitting majors per draw

The fix lowered the mean by {sit_gap} majors a draw, and the baseline's own three draws spread over {sit_base_spread} majors. Its first draw, the one in results.tsv, found only {sb1} major, and the passing set's one sitting major in three draws was about the coat's colour.

Beside that fall to {sit_kept_mean}, no change moved the posture check, which measures the seated spine's length and how far the hip jumps between frames of the sit-up and get-up. It failed {posture_pass} lines on the passing set and {posture_base} on the baseline.

Every change in rounds [[2]] to [[5]] and round [[10]] was aimed at the seated pose. It kept a raised seated head with slimmer forelegs in round [[5]], and in round [[10]] still slimmer forelegs drawn together, after its judges found no front leg. The judges flag less, and the posture has not moved.

## 🔭 How far does one set's score move between draws?

The capybara's score moves by as much as {r10_spread} between draws on near-identical frames, going by round [[10]]'s three candidates, each a change to the seated pose alone. The bars show the three scores.

::bars r10_c1 r10_c2 r10_c3 | hi=r10_c2 | labels=first second third | cap=Three changes to the seated pose, judged the same night

The README calls that move about {readme_move}, and the middle change (cfc7eca), the one the loop kept, sits at the bottom of it. The passing set's own frames moved by {kept_spread} over three draws, and the baseline's ran from {base_d3} to {base_score}.

No kept change moved the score more than that. The biggest, round [[12]]'s coat, was worth {big_step}. With swings of {r10_spread}, the lowest of three draws can be a lucky one, and each keep hands the next round that score to beat.

The ladder fell by {ladder_drop}, and the first and last sets, each judged three times, sit {gap} apart. I cannot tell which kept change was a real gain and which a lucky draw, because each was judged once.

## 🔁 Back to the golden coat

Round [[12]]'s coat change left a better capybara than the one the loop started with. It averaged {kept_mean} over three draws against the baseline's {base_mean}. It passed once and failed twice.

The loop got there in {n_keep} kept changes, each on one draw, so it did not improve the capybara with each step. Its sitting frames draw fewer majors and fail the posture check as often as before, so the sitting fix is unproven.

Every change it kept answers a fault its judges named, and the README records one step of yours in the run, the launch cap you lifted after round [[7]].

📚 `results.tsv` (every candidate's row), `rejudge.tsv` with `rejudge/run-1`, `rejudge/run-2` and `rejudge/LOG.md` (the redraws), `round-12/cand-1/result.json`, `baseline.out`, `README.md` (the clock), `ASK.md`.

::checker loops=2 raised=9 fixed=8 open=1 tokens=1212005 seconds=167
