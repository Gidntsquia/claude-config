# Report style

How a report for the user is written: the screens of an unattended run's report (`autopilot.py report`), the
evaluator's cards, its question and `plans/EVAL.md`. The report-writer's essays have their own page (`skills/write-report/`).
The approved example is report A of the audit of run 1207-0a35; one of its screens is quoted at the end.

1. **Each screen opens with `**Answer:**` and one plain sentence.** The sentence is the screen's result, made from
   the run's data, so a reader who stops there has it. A subject that runs over two screens repeats the same Answer
   on both.
2. **Plain names.** A builder is "the Schema builder" (the `Name:` line of its direction), a check is its short
   title, a round is "round 2". An id such as `b1`, `k2` or `c13` is written only inside an HTML comment.
3. **Full sentences.** Every line under the Answer is a sentence with a subject and a verb, ending in a full stop.
   A label with a value ("Cost: $4.10") is rewritten ("It cost $4.10.").
4. **Sources go in HTML comments.** The file, log or commit a line rests on is named in `<!-- src: ... -->`, which
   no screen shows and a reader of the file can follow.
5. **Times are US Eastern.** A clock time reads "5:34 PM ET"; a length reads "14 min" or "2 h 5 min".
6. **Quote, do not retell, what someone else decided.** The user's idea, a direction and the judge's reason stand
   in their own words, in double quotes.
7. **A question to the user opens the same way.** One plain sentence on what was run and what was seen, in these
   names, then the question.

## What the unattended report prints

`REPORT.md` shows only the screens' pictures. Over each picture a comment holds the screen's title, its
`**Answer:**` line and its sentences as `- ` lines; a second comment, `<!-- src: ... -->`, names the files behind
them and which id each builder's name stands for.

| Screen | Its Answer |
|---|---|
| The app | "The app is built and waits for your yes to go on main; all 12 checks pass." |
| one per gallery item | "Given "<input>", the app produced this." |
| Directions tried (one per phase) | "The Schema builder's version was kept in phase 1." |
| What was checked | "All 12 checks passed." or "2 of 12 checks failed: <short titles>." |
| Open notes | "No problems are open." or "3 problems are still open on the kept version." |
| The run | "The run took 2 h 5 min and cost $54.32 over 3 phases and 6 rounds." |

A run that stopped at its round limit says so in place of the cost: "The run stopped at its round limit in phase 2
and kept no version."

## What EVAL.md prints

`plans/EVAL.md` is text that other agents read, written as screens (`agents/evaluator.md`, EVAL.md format): the
`Verdict:` line stays under the title, each heading starts a screen that opens with its Answer, a criterion keeps its
`[x]` or `[ ]`, and requirement numbers and evidence sit in comments. `md2screens.py --check` refuses a screen without
its Answer, a line that is no sentence and an id outside a comment. On the phone path `phone-shot.sh <out> screens
plans/EVAL.md` draws one picture per screen in this report's look, with a tick or a cross before each criterion.
The evaluator's cards have the same look: `phone-shot.sh <out> card <label> <title> <answer> [source]` draws a banner,
a title and an Answer sentence over one piece of evidence (a picture, a page, a markdown file or a terminal).

| Screen | Its Answer |
|---|---|
| the spec's title | "The work goes back to the worker, because 2 of 9 criteria failed." |
| Fix next | "Two things must be fixed first, and the first is that the note list forgets the last note." |
| Criteria | "7 of 9 criteria pass; the note list and the test run fail." |
| Amended | "One amendment was added to the plan." |
| User said | "You said three things during the eval." |

## The example

Screen 8 of report A, as approved:

```
# REPORT A - 8 of 11
## Three ways of working
**Answer:** The three builders really did start out working differently, but each restart put them back on the same code, and by round 6 their versions were almost the same.

- **Schema builder:** told to let "one JSON schema file" drive the validator, the AI's first-draft prompt and the page layout. The round 1 judge kept it for exactly that one file. <!-- src: approaches/b1.md, logs/j.r1.a1.log -->
- **Template builder:** told to keep "one HTML template file per assignment type" holding all fixed wording. By round 5 it had given up its own Word-file library and used the Test-first builder's hand-written Word writer instead. <!-- src: approaches/b2.md, ASSUMED.md -->
- **Test-first builder:** told to write the tests for each phase before the code. The round 4 judge kept it for its tests. <!-- src: approaches/b3.md, logs/j.r4.a3.log -->

In round 6 all three started from the same code and added 55, 42 and 52 lines. The judge called the results "almost the same line for line". <!-- src: f39161f, e5bc984, 261d31b, JUDGE.md -->
```
