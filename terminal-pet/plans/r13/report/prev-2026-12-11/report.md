# The sit the loop left contorted

> It's pretty good. There were a few rounds where it looked good, and it still looks good now. But, the sitting animation is still weirdly contorted. My main focus is getting the worker/judge loop to figure this out themselves and fix it without my input
~ you, by eye, in the planner session quoted in `plans/PLAN.md` (December 2026)

The loop is [[round 13]]'s keep-or-reset.

At 3:54 on Friday afternoon the judges finished with the sitting animation of the first candidate in round [[4]] (b0d69b0), and the second pass confirmed {seat_41} in the sit itself. The second pass is a fresh reader that keeps or throws out each fault a judge rated major.

With the situp and the getup, the moves into and out of the sit, that candidate carried {trio_41} of its set's {s41}. It sits near the middle of the candidates on both counts, so it stands in fairly for the others the loop aimed at the sit.

But the kept best (1925c64), the drawing that candidate had to beat, carried {trio_12} in its sit and moves. The candidates the loop aimed at the sit averaged {trio_mean} there (n = {trio_n}, from {trio_31} to {trio_33}) against that {trio_12} from one judging.

---

The worker/judge loop kept one change, in round [[1]], worth {kept_drop} on a single judging, then found the sit by itself and aimed every later round at it without keeping a thing. The sit you called contorted is the one it still draws.

## 🧮 How far did the kept score fall?

The worker/judge loop's kept score fell once, by {kept_drop} in round [[1]], and then sat still for three rounds. A set's score counts the confirmed majors, summed over three judges and ten animations, and lower is better.

The bars give the kept score at the baseline and after each round.

::bars base_score kept_r1 kept_r2 kept_r3 kept_r4 | labels=baseline round_1 round_2 round_3 round_4 | cap=kept score, confirmed majors, lower is better

The winner of round [[1]] (1925c64) worked on the roll's legs, yet the roll went only from {base_roll} to {k_roll} while the sit went the other way, from {base_seat} to {seat_12}. With one judging on each side, the loop's fall of {kept_drop} is unproven. The day's launch cap stopped the run after round [[4]], at {hours_used} of the {hours_total} you allowed.

## 🔀 How close did the later candidates come?

None of the worker/judge loop's later candidates got under the kept best, and the closest scored {later_min}.

The table lists every candidate beside the score it had to beat.

::table candidate | score | to beat ;; [[1.1]] | {s11} | {base_score} ;; [[1.2]] | {s12} | {base_score} ;; [[1.3]] | {s13} | {base_score} ;; [[2.1]] | {s21} | {kept_r1} ;; [[2.2]] | {s22} | {kept_r1} ;; [[2.3]] | {s23} | {kept_r1} ;; [[3.1]] | {s31} | {kept_r2} ;; [[3.2]] | {s32} | {kept_r2} ;; [[3.3]] | {s33} | {kept_r2} ;; [[4.1]] | {s41} | {kept_r3} ;; [[4.2]] | {s42} | {kept_r3} ;; [[4.3]] | {s43} | {kept_r3} | cap=round.candidate, confirmed majors, lower is better

The candidates averaged {cand_mean}. In rounds [[2]] and [[3]] the loop redrew only the sit and its two moves, and every other animation kept the kept best's own frames. The judges still gave those unchanged animations anywhere from {rest_min} to {rest_max}, against the kept best's {rest_12}.

That swing is wider than the gap between the closest candidates and the kept best. The first candidate of round [[3]] (d6f7d40) drew {trio_31} in the sit and its moves, the fewest of any candidate the loop aimed at the sit. It still went in the bin at {s31}, because the unchanged animations it carried drew {rest_31}.

I cannot tell from these scores whether any candidate drew a better sit. The loop found the sit without you, as most of the kept best's judges ranked it worst after round [[1]], but most candidates aimed at it drew more than the unchanged sit's {base_trio} to {trio_11} over four judgings.

## 🔁 Back to that Friday sit

Every judge of round [[3]] had seen a forward crouch with no neck, so the worker slid the seated body of round [[4]]'s first candidate (b0d69b0) forward under the head and thinned its forelegs.

That candidate went in the bin at {s41}, its sit and moves still carrying {trio_41} against the kept best's {trio_12}. The loop kept drawing 1925c64, as it had since round [[1]].

The study's posture lines, its own ruler for a bent spine, failed as often on every candidate as on the kept best, and on the last one once more. The judge log names another animation as the target of most sets because it records each set's own worst animation, while every round after the first aimed at the sit.

So the worker/judge loop found the sit without your input, and by round [[4]] it had still kept no fix for it. The sit stays as contorted as you saw it. Judging the kept best again beside each round's candidates would show how far its own score swings.

📚 Each set's `result.json` under `round-N/`, each round's `judge.out`, `state.json`, `results.tsv`, the frame dumps under `ans/` and one judge's reply on the sit. Every figure is keyed in `numbers.json`.

::checker loops=1 raised=6 fixed=4 open=2 tokens=915926 seconds=132
