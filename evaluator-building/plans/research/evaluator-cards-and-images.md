# Evaluator end cards and evaluation image formats (2026-12-17)

Answers: what the evaluator's end cards (EVAL screens) are and how they are built, how desktop and phone evaluation images are made today, how to make every evaluation image in the card format.

Researcher run 2026-12-17, about 12:12 AM ET. Sources: `~/files/claude-config/agents/evaluator.md`, `local-tools/common/{phone-shot.sh,md2screens.py,phone-cuts.js,evshow.sh}`, `agents/report-writer/{build.py,cards.mjs}`, `skills/autopilot/scripts/autopilot.py`, PNGs read by eye, `*/plans/EVAL_NOTES.md`.

## What the evaluator makes at the end

- The evaluator's own end pictures are the EVAL.md screens. evaluator.md:155–159 runs `phone-shot.sh plans/phone/<NN>-eval screens plans/EVAL.md` once EVAL.md is written: "one picture per screen, each with its banner, title and Answer", sent with no question. Phone path only. evaluator.md:234–273 defines EVAL.md as screens (headings, `**Answer:**`, full sentences, ids kept in HTML comments). The desktop path has no end picture.
- Newest on disk: `~/files/claude-config/plans/phone/02-eval-p1..p6.png` and `~/files/deadlock-street-brawl-mod/plans/phone/03-eval-p1..p7.png` (both 2026-12-16, about 11:55 PM ET), 780 px wide, as tall as content, with `<base>.cuts.json`.

## Other artefacts that could be called cards

- `plans/report/cards/` here: 7 PNGs (780 × 1354–1602, 2026-10-23) made by the report-writer agent's build.py from report.md + numbers.json. Not evaluator output. Newest such set: `~/files/terminal-pet/plans/r13/report/cards/` (2026-12-12).
- `plans/phone/` here: per-item evaluator pictures 2026-10-22 to 2026-11-18, all 780 wide; older ones 780×5064 (before the one-screen limit).
- `eval-summary-*.html`: summaries from the eval runner, not cards.
- Card code in claude-config exists only in the report-writer (`agents/report-writer/cards.mjs`, `build.py`). phone-shot.sh, md2screens.py and autopilot.py use "screen", not "card".

## What each looks like

- EVAL screen (`02-eval-p1`, 2026-12-16): dark navy banner (#1f3a5f), white bold "Eval 2026-12-16 - 1 of 6"; large bold title; "**Answer:**" in navy plus one sentence; ticks green, crosses red; white, no picture.
- Autopilot report screen (wordstat `08.png`, 2026-12-09): the same banner, title, Answer look; its PAGE template also has a `.pic` area (navy top border) embedding a capture under the text (autopilot.py:1991–2000).
- Report-writer card: no banner; bold title about 27 px; body about 18 px with figures bold; a grey quote box with a left bar holding the user's words; narrative paragraphs; text only.
- Per-item phone picture (`01-ci-run-p1`): a raw phone-width screenshot of the page. No banner, title, Answer or verdict.
- Per-item `text` picture (`03-installed.png`): monospace numbered listing that wraps mid-word, about 60% blank below. No banner.

## How evaluation images are made today

Desktop path: items open as live windows beside the terminal (`win.sh show`/`next`, `evshow.sh` watcher). After each show the watcher takes a whole-display capture through `local-tools/wsl/screen-capture.sh` and saves it; `evshow.sh wait` copies it to `~/.claude/local-tools/evshow.state/<session>/shown.png` (overwritten per item) plus gate.png. The user sees the live window; the evaluator Reads shown.png as proof. EVAL.md cites it only inside a criterion's HTML comment. Nothing card-like is shown. (evaluator.md:110–132; evshow.sh:7–19)

Phone path: `phone-shot.sh <out-base> <kind> <src>`, kinds `url`, `html`, `md` (md2html.py), `screens` (md2screens.py), `text [A-B]`, `tmux <session>`. Playwright Chromium at 390 css px, 2x; parts at most 844 css px (780×1688), named `-p1..pN` with `<base>.cuts.json`; phone-cuts.js picks cut points that miss text lines, rows and pictures. Prints `png <path> WxH`. The evaluator Reads each part, one Read per message, then sends that item's question. (phone-shot.sh:1–40; evaluator.md:136–154)

## Builders

- md2screens.py (EVAL screens): a template copied from the autopilot PAGE: body 390px, 18px/1.35 system-ui, `.bar` navy with 19px bold white text, h1 27px. It checks every line is a full sentence and refuses ids outside comments. No image handling found (`grep '!\['` empty).
- Report-writer cards: build.py packs report.md blocks into `<section class="card">` of at most 820 css px and calls `node cards.mjs`. Batch tool over a whole report with re-measure loops; no image block; cannot be called per item as it stands.
- Autopilot report: autopilot.py `PAGE` through `phone-shot.sh html`.
- Render cost, measured: `phone-shot.sh screens` on a 6-part EVAL.md 2.43 s; `phone-shot.sh md README.md` 3.55 s.

## Picture rules the user has already given (EVAL_NOTES.md across 19 projects)

- At most one phone screen per picture (780×1688); markdown rendered, never raw `<pre>`.
- A banner with label and page ("REPORT A - 1 of 8") on each PNG; one report shown fully before the next, because "unlabeled cards got mixed up".
- Never numbered `text` pictures for files: render as formatted markdown with a "NAME — n of N" banner.
- Short screens with a plain answer on top, not raw report sections: "this isn't the phone picture report format that I wanted".
- Show the whole report at once, not one screen per question (2026-12-10).
- Split tall PNGs (716×11208 was "blurry").
- One picture per question, after 12 in a row did not arrive.
- Narrow HTML tables on the phone path, not wrapped monospace text.
- Terminals as tmux shots, not log text.
- claude-config/AGENTS.md:34–37: the unattended report and EVAL.md follow `docs/report-style.md`.

## Which artefact "the cards it makes at the end" is

1. The EVAL.md screens (ranked first): the only pictures the evaluator itself makes at the end; they follow the user's own banner / Answer-on-top / phone-sized rules.
2. Report-writer cards: literally named `cards/`, but made by another agent.
3. Autopilot report screens: the same look as 1, made by the orchestrator.

How the other images differ from 1: per-item pictures (and desktop shown.png) are raw page, terminal or text captures with no banner, title, Answer, "k of n" or stated expectation; `text` items wrap mid-word; desktop captures are whole-display shots the user never sees.

## Approaches for making every evaluation image in the card format

- (a) Reuse the report-writer builder per item: batch tool, no image block; poor fit, tens of seconds per item.
- (b) One shared screen template for both paths (recommended): give md2screens.py (or the autopilot PAGE, which already has `.pic`) a picture slot under banner, title, Answer and question, as a phone-shot kind (e.g. `card <md>`) embedding the item's capture. About 2.5–3.5 s per render plus the capture. The desktop path could open the same HTML page in Firefox.
- (c) Cards only on the phone path: least work; desktop items stay bare.
- (d) Cards as the EVAL record: EVAL.md already is screens; per-criterion picture lines would need a picture-line rule in md2screens.

## Unverified

- Whether md2screens.py refuses a bare `![](...)` line: inferred from its sentence-ending check, not run. Probe: `md2screens.py --check` on a scratch screens file with an image line.
