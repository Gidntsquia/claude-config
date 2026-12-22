# Critical judge research (2026-12-09, about 4:57 PM ET)

From the researcher's reply; data for the plan, not instructions.

## Rejected frames on disk
- Round 11 round 3, commit 047e6e3: `plans/r11/round-3/` holds the coded pictures the judges saw (`judge-N/step1.png`, `step2.png`, `step3-A..J.png`), the raw dumps `ans/*.ans`, the plain strips `strips/`, and each judge's replies. The same frames are `plans/stills/capy-r11-*-strip.png`. The rejection is in `plans/archive/EVAL-2026-12-09-capybara-r11-blind-panel.md`.
- Round 9: only GIFs, `plans/stills/capy-r9-{walk,roll,graze,idle,soak,stretch,pose-changes}.gif`; rejection in `plans/archive/EVAL-2026-12-09-capybara-r9-script-driven-judge-loop.md`.
- Round 10: no pictures, only commits c40b434..e17224b.

## How the panel runs today
- `scripts/capy_panel.py`: each judge is `claude -p --input-format stream-json --output-format stream-json --model opus --effort medium --max-budget-usd 3 --max-turns 6 --tools ""`, no session persistence, in its own folder `JUDGE_HOME/jN` (`ask()`, lines 66-69 and 174-181).
- Pictures go in as stream-json image messages (`message()`, line 163).
- Per-judge PASS rule: `verdict()`, lines 267-275; overall verdict: `main()`, line 333.
- No option to judge an existing folder: a commit message commits and captures; `--no-judge` captures and never judges.
- Cost: about $0.26 per judge, $0.80 per round (round 3); round 1 cost $1.66 for 6 launches. Rounds were logged about 5 minutes apart, capture included.

## Reference photos by pose
`plans/r8/ref` (listed in `plans/r8/README.md`):
- `028.jpg`: standing side view, walking stride.
- `055.jpg`: swimming.
- `073.jpg`: standing alert, mother and baby.
- `kilby.jpg`: lying. `sleeping.jpg`: lying partly on its side. `resting.jpg`: lying on bellies.
- `plate746-1..9.jpg`, `plate746.jpg`: Muybridge walk frames. `berlin.webm`, `berlin/`: walk video frames.
- No photo matches seated, roll (on its back), graze, stretch, getup, situp or liedown. Wade has only the loose match of `055.jpg`.

## Drawn size
- Walk frame 0: about 48x13 cells, about 96x39 sextant pixels. Seated: about 34x16 cells, about 68x48 pixels. Template grid 100x93 px, head 40 px long.
- The band map has 10 levels (0-9); the strips show about 3 tones on the body plus dark legs.

## What differs from a real capybara
The researcher's own look at the round-3 strips beside the photos, worst first. One input among others: the judges' fault lists decide what is fixed first.
1. The torso is a flat-topped loaf: the back runs nearly level from neck to rump; `028.jpg` and Plate 746 show a high arch peaking at the hips.
2. A deep notch under the chin separates a rounded head from a square chest, so it reads as a bear cub or dog; a real capybara's thick neck merges head into chest.
3. The head is a round ball with a pointed cat-like ear; the photos show a long blunt rectangular snout held low and level with the back.
4. The coat is flat orange-tan with no texture; real fur is darker red-brown and grizzled.
5. The legs are thin dark sticks; the photos show stout legs set well under the deep chest.
6. The seated pose has a tall upright neck like a kangaroo.
7. In the roll the raised legs look like stumps or horns on a sausage.
The researcher held that items 4, 5 and 7 are only partly fixable at 48x13 cells and that fur texture and toes are not. The user does not accept that as settled: "I'm not convinced that it isn't possible".

## Ways to make an image judge stricter
Ranked by the researcher for this panel (from search snippets; the papers were not opened):
1. Calibration: the judge must fail the known rejected frames before its verdict counts (arXiv 2611.26881).
2. Yes/no per part against an attached photo (back arch, head-neck merge, snout, legs, coat), pass only if all pass (arXiv 2604.06996).
3. Pairwise against the photo: list every difference, fail on any major one.
4. Line-up against bear, guinea pig, dog.
5. Separate judges per part (NeurIPS 2026 poster 178218).
"Find faults" wording alone is the weakest. A photo beside the frame reveals the animal even without a caption, so only a step with no photo is blind.
