<!-- wordstat: each screen is a picture; its title, Answer and sentences are the comment over it, then a comment with the files behind it and the builders' ids (docs/report-style.md) -->

<!-- part -->
<!-- 1 of 13: The app
**Answer:** The app is built and waits for your yes to go on main; all 7 checks pass.
- You asked for this: "I simply want the different builders to go in different directions once they start each phase so that we explore the build space more".
- The command that starts it is "python3 wordstat.py --html samples/note.md".
-->
<!-- src: DIRECTIVE.md; results/b2.r2.json; state.json -->
![screen 1](report/01.png)

<!-- part -->
<!-- 2 of 13: Reading time of the field notes
**Answer:** Given "python3 wordstat.py samples/note.md", the app produced this.
-->
<!-- src: gallery item 1, gallery/index.html -->
![screen 2](report/02.png)

<!-- part -->
<!-- 3 of 13: The page for the field notes
**Answer:** Given "python3 wordstat.py --html samples/note.md", the app produced this.
-->
<!-- src: gallery item 2, gallery/index.html -->
![screen 3](report/03.png)

<!-- part -->
<!-- 4 of 13: Directions tried, phase 1
**Answer:** The Library first builder's version was kept in phase 1.
- The Single file builder had this direction: Put everything in one short wordstat.py that reads the note line by line, with no other files.
- The Library first builder had this direction: Build a small wordstat package with a pure analyze(text) function returning a result record, and keep wordstat.py a thin command-line wrapper.
- The Edge cases builder had this direction: Write a test suite of tricky little notes first, then make the counter pass them by cleaning the whole text in regex passes.
-->
<!-- src: directions/p1/b1.md to b3.md; judge/r1/JUDGE.md; findings/b<k>.r1.json; results/b<k>.r1.files.txt; names: the Single file builder is b1, the Library first builder is b2, the Edge cases builder is b3 -->
![screen 4](report/04.png)

<!-- part -->
<!-- 5 of 13: Directions tried, phase 1 (2)
**Answer:** The Library first builder's version was kept in phase 1.
- The judge kept the Library first builder's version and said: "The phase 2 page can use the Library first builder's version's counting function as it is, so the word and minute rules live in one place. The Library first builder's version has tests on the counting itself and a ready JSON form of the results, both useful for building the page. The others would need restructuring before phase 2; the Edge cases builder's version's one extra (unclosed fences) is a small fix to add to the Library first builder's version later."
-->
<!-- src: directions/p1/b1.md to b3.md; judge/r1/JUDGE.md; findings/b<k>.r1.json; results/b<k>.r1.files.txt; names: the Single file builder is b1, the Library first builder is b2, the Edge cases builder is b3 -->
![screen 5](report/05.png)

<!-- part -->
<!-- 6 of 13: Directions tried, phase 1 (3)
**Answer:** The Library first builder's version was kept in phase 1.
- Only the Single file builder's first version kept all its code in one file, wordstat.py with 50 lines; the Library first builder's had 5 code files with 124 lines and the Edge cases builder's 2 code files with 141 lines.
- Only the Library first builder's first version changed tests/__init__.py, tests/test_analyze.py, wordstat_core/__init__.py and wordstat_core/analyze.py.
- Only the Edge cases builder's first version changed README.md, tests/notes/ (10 files) and tests/test_wordstat.py.
-->
<!-- src: directions/p1/b1.md to b3.md; judge/r1/JUDGE.md; findings/b<k>.r1.json; results/b<k>.r1.files.txt; names: the Single file builder is b1, the Library first builder is b2, the Edge cases builder is b3 -->
![screen 6](report/06.png)

<!-- part -->
<!-- 7 of 13: Directions tried, phase 2
**Answer:** The SVG chart builder's version was kept in phase 2.
- The Template file builder had this direction: Keep the page as a separate HTML template file with CSS bars, filled in by Python's string.Template, so the look can be edited without touching code.
- The SVG chart builder had this direction: Draw the top-word bars as an inline SVG chart built in Python, scaled to the screen width through its viewBox.
- The Native meters builder had this direction: Show each top word as a built-in HTML `<meter>` element in a table, so the browser draws the bars and the page works even with styles off.
-->
<!-- src: directions/p2/b1.md to b3.md; judge/r2/JUDGE.md; findings/b<k>.r2.json; results/b<k>.r2.files.txt; names: the Template file builder is b1, the SVG chart builder is b2, the Native meters builder is b3 -->
![screen 7](report/07.png)

<!-- part -->
<!-- 8 of 13: Directions tried, phase 2 (2)
**Answer:** The SVG chart builder's version was kept in phase 2.
- The judge kept the SVG chart builder's version and said: "The SVG chart builder's version draws a plain bar chart: each bar's length matches its word's count, and the count sits at the end of the bar. The Native meters builder's version's bars are the browser's built-in gauges, so their colour and shape change from browser to browser, and its counts sit in a far-right column, away from the bars. The SVG chart builder's version has its trade-offs too: words longer than 14 letters are cut short, and the text shrinks on very narrow screens. The Native meters builder's version has a more accessible table and cleaner argument handling."
-->
<!-- src: directions/p2/b1.md to b3.md; judge/r2/JUDGE.md; findings/b<k>.r2.json; results/b<k>.r2.files.txt; names: the Template file builder is b1, the SVG chart builder is b2, the Native meters builder is b3 -->
![screen 8](report/08.png)

<!-- part -->
<!-- 9 of 13: Directions tried, phase 2 (3)
**Answer:** The SVG chart builder's version was kept in phase 2.
- Only the Template file builder's checker raised "Heading ending in "#" loses the "#"".
- Only the Template file builder's first version changed tests/test_render.py, wordstat_core/page.html and wordstat_core/render.py.
- Only the SVG chart builder's first version changed tests/test_page.py.
- Only the Native meters builder's first version changed tests/test_cli.py and wordstat_core/__init__.py.
-->
<!-- src: directions/p2/b1.md to b3.md; judge/r2/JUDGE.md; findings/b<k>.r2.json; results/b<k>.r2.files.txt; names: the Template file builder is b1, the SVG chart builder is b2, the Native meters builder is b3 -->
![screen 9](report/09.png)

<!-- part -->
<!-- 10 of 13: What was checked
**Answer:** All 7 checks passed.
- "Counts words and minutes" passed.
- "Lists the top five words" passed.
- "Handles empty and short notes" passed.
- "Reports a missing file" passed.
- "The page shows the note's numbers" passed.
- "Standalone page, name as fallback title" passed.
- "Bars in proportion on a phone" passed.
-->
<!-- src: results/b2.r2.json; criteria.json -->
![screen 10](report/10.png)

<!-- part -->
<!-- 11 of 13: Open notes
**Answer:** No problems are open.
-->
<!-- src: findings/b2.r2.json; NOTDONE.md; names: the Template file builder is b1, the SVG chart builder is b2, the Native meters builder is b3 -->
![screen 11](report/11.png)

<!-- part -->
<!-- 12 of 13: The run
**Answer:** The run took 19 min and cost $4.32 over 2 phases and 2 rounds.
- It used 1.12 million tokens.
- Asking you took 1 min.
- Waiting for the first builder took 1 min.
- The work took 17 min.
- It began at 1:29 AM ET and ended at 1:48 AM ET.
- The run started 6 builder sessions and kept 1 version.
- Phase 1 took 1 round, and the Library first builder's version came out best.
- In phase 1 the other versions were set aside: the Single file builder's (4 of 4 checks) and the Edge cases builder's (4 of 4 checks).
- Phase 2 took 1 round, and the SVG chart builder's version came out best.
-->
<!-- src: logs/; state.json; names: the Template file builder is b1, the SVG chart builder is b2, the Native meters builder is b3 -->
![screen 12](report/12.png)

<!-- part -->
<!-- 13 of 13: The run (2)
**Answer:** The run took 19 min and cost $4.32 over 2 phases and 2 rounds.
- In phase 2 the other versions were set aside: the Template file builder's (7 of 7 checks) and the Native meters builder's (7 of 7 checks).
- On the versions kept, the checkers found 0 problems: 0 fixed, 0 left with the builder's reason, 0 still open.
- The judge compared versions 2 times.
- The merge waits for your yes.
- This run did not exercise these parts of the system: findings send-back, reseed.
- The cost leaves out the director, orchestrator and evaluator sessions and the live checks' model calls.
-->
<!-- src: logs/; state.json; names: the Template file builder is b1, the SVG chart builder is b2, the Native meters builder is b3 -->
![screen 13](report/13.png)
