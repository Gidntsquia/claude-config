# Report replan research (2026-12-07, 11:28 AM ET, tier repo)

Paths are in the claude-config clone unless they start with `/home`. `autopilot.py` = `skills/autopilot/scripts/autopilot.py`.

## Report code today
- Screen list: `screens()` :1662, calling `report_gallery()` :1632, `fit()` and `pages()` :1561.
- Screen PNGs and `REPORT.md`: `cmd_report()` :1732. The loop at :1746-1760 fills the `PAGE` template (:1540) and runs `phone-shot.sh <base> html <page>`; `REPORT.md` is written at :1762-1765; :1759 checks each PNG is exactly 780x1688; :1763 adds a second `![output](gallery/...)` link per output.
- Gallery capture: `job_gallery()` :824 runs `phone-shot.sh <base> <kind> <src>` per item. A run without gallery items copies `results/main.r<n>.<cid>*.png` of its first 4 `screen` criteria (:1645-1657). A capture is a full page 780 px wide cut into `-pN` parts of at most 780x1688 (`local-tools/common/phone-shot.mjs`:16-33); the report uses `pictures[0]` only (:1708).
- `finish --what --start` writes the job file `what.json` (`{"what","start"}`, :1476), read by `build_says` :704. Not in `state.json`.
- `criteria.json` items: `id`, `text`, `check`, `screen`, `serve`, optional `short` (required for new runs, `SHORT_MAX`, :199-203). Gallery items: `title`, `input`, `screen`, `run`, `serve` (:213-218, :244).
- Checker findings: `checks/b<k>.r<rnd>.md` after `## Checker`, lines starting `finding:` or `note:`, read by `checker_lines()` :713. `agents/checker.md`:27 tells the checker how to write a `finding:` line, :31 a `note:` line. Builder not-done lines: `NOTDONE.md`, `- [<time>] <who>: <text>` (`assumed()` :1117, regex :1686).
- Idea sentence: `DIRECTIVE.md`, heading `## The user's words`, first quoted bullet (`agents/director.md`:37).
- `phone-shot.sh md` builds an HTML page and passes it to `phone-shot.mjs`, which clips at fixed steps of 844 css px (:16, :22, :33), not at element edges. Image CSS is `img{max-width:100%}` (`local-tools/common/phone-shot.sh`:23).
- Tests: `test/machine/autopilot-report.bats` (`feature:autopilot`), `test/quick/phone-md.bats` (`feature:phone-pictures`).

## Sliced pictures
Two cuts. (1) Inside a screen PNG the capture sits in `.pic{flex:1;min-height:0;overflow:hidden}` on a body fixed at 390x844 (`autopilot.py`:1542, :1549-1550), so it ends at whatever pixel the screen ends. (2) The md part split clips the rendered `REPORT.md` every 844 css px, through whatever is there.

Approach that fits: the capture tool measures in the browser where text lines and table rows end (`page.evaluate` in `phone-shot.mjs`, `script.evaluate` in `local-tools/macos/phone-bidi.py`) and writes those cut points beside the PNG; `autopilot.py` only reads the numbers to set the picture's height, and the md split uses block edges as part boundaries. Scanning PNG rows in stdlib Python was set aside: it cannot see row edges and breaks on table borders.

## Blank gaps
Every screen PNG is a fixed 780x1688 even with three lines on it, and `REPORT.md` shows it at full height. Page CSS is not the cause. Fix that fits: the screen page takes its content's height up to 844 css px (`max-height` in place of `height`), the shot is as tall as the content, and the :1759 check becomes "780 wide, at most 1688 tall".

## Old run 1206-ebd5
- Folder: `/home/jaxon/files/mcps-assignment-creator/plans/auto/1206-ebd5` (no `gallery/` folder, no `what.json`).
- The product is a skill, not an app. README (:25-77) gives install steps (`sh tools/package.sh`) and test-set commands (`sh tools/generate.sh out/eval`, `python3 tools/check_rules.py`).
- 13 criteria c1-c13, each with `text` and no `short`; c8-c13 have `screen`.
- The 4 gallery captures are committed sample files, produced by no command: c8 `samples/g6-practice/handout.html`, c9 `samples/g7-lab/handout.html`, c10 `samples/g8-cer/handout.html`, c11 `samples/g7-quiz/handout.html`.
- Its `DIRECTIVE.md` has the idea sentence ("I want to make a middle school assignment creator ...").
- Earlier rounds reported on a scratch copy of the project with `autopilot.sh report --run 1206-ebd5`; the real project was not touched (`plans/WORKER_NOTES.md` lines 6, 21, 31).
