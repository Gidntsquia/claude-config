# Research for the Fable 5.2 runs (2026-12-09, checked 1:49–1:51 PM ET)

## Pricing

Source: https://platform.claude.com/docs/en/about-claude/pricing (1:51 PM ET).

- Fable 5.2: $8 input / $40 output per MTok; cache read 0.025x input ($0.20); cache write 1.25x (5 min) and 2x (1 h), unchanged; no long-context surcharge. Fast mode ($16/$80), batch (50% off) and US-only inference (1.1x) exist and are not used by these runs.
- `tally.py:57-67` holds `PRICES`; entries are `(input, output[, cache-read multiplier])`, cache read defaulting to 0.1x (`tally.py:54-55, 81`).
- `price_for` (`tally.py:70-74`) matches by longest `startswith` prefix, so `claude-fable-5-2` is caught today by the `fable-5` entry at $10/$50 and 0.1x. An entry keyed `fable-5-2` wins over it by length and touches no other model.
- An unmatched model returns None and prints "?" (`tally.py:312, 429, 448`).
- The report footnote text is at `tally.py:489-490`.
- Other list prices that differ from the table (Fable 5.1 cache read 0.025x, Sonnet 5.5 cache read 0.05x, Opus 4/4.1 $15/$75) are left as they are: the user chose "New rows only".

## Run setup conventions

- `METHODS.md:203-216` (08-fable51-low): "No skills, no `.claude/` dir in the run dir — same bare setup as 01/04." Launch `cd runs/08-fable51-low && claude --model fable --effort low`. Paste: SPEC.md with "Build this project in the current directory. Verify every acceptance criterion yourself."
- `METHODS.md:244-265` (16-sonnet55-medium): model pinned by full id "because 07's `--model fable` resolved to a different model".
- `RUNBOOK.md:162`: preflight requires no `.claude` in the run folder.
- Run folders 08, 16, 18 are each their own git repo with a GitHub remote; 19 is not a git repo.
- state.json row keys for 08: `id, models, status, date, total_tokens, criteria_met, notes, effectiveness, repo, active_minutes`. Top-level keys besides `runs`: `all_runs_closed, created, experiment, phase, phase_note, spec_frozen`. Rows exist for ids 01–18 only.
- Claude Code 2.1.340: `--model` takes a full model name; `--effort` takes low, medium, high, xhigh, max.

## Tally and missing transcripts

- `tally.py --all` reads every folder under `runs/` (`tally.py:498-510`); flags are `--all`, `--json`, `--report`. No registration is needed for a new folder; a state.json row only supplies status and notes (`tally.py:389-392`).
- Transcripts are looked up at `~/.claude/projects/<slug of run dir>` plus alias slugs (`tally.py:30-32, 187-198`) and `<run dir>/.usage-log/*.jsonl` (`tally.py:255`). It writes only REPORT.md (`tally.py:492`).
- `~/.claude/projects/` has no folder for any `runs/*` directory today, so `tally.py --all --report` would rewrite REPORT.md with empty counts for 01–17. REPORT.md (generated 2026-09-30) is the only place their numbers survive.
- REPORT.md has no rows for 18 and 19: both ran after 2026-09-30.

## Environment today

A session started in a run folder inherits from `~/.claude/settings.json`: model "sonnet", effortLevel "xhigh", outputStyle "Concise", promptCacheTtl "1h", autoCompactWindow 200000; hooks on PostToolUse, PreToolUse, SessionStart, SubagentStart, SubagentStop, UserPromptExpansion; `modelSettings` has `claude-fable-5-1` → low and no `claude-fable-5-2` entry; 9 skills, about 15 agents, the run-agent MCP server, CLAUDE.md (709 B) plus CLAUDE.local.md (1538 B). What run 08 inherited in September is recorded nowhere; its Claude Code version is not recorded either.

## Steering record

No transcript of any past run is on disk. RESULTS.md, "Experiment-validity caveats" item 1, lists the topics for runs 01–03 (11–15 messages each): in-game styling with reference images, GitHub Pages deployment, "remove personal insight", "adjust the numbers until agreement is higher", test on Deathy's Lash, then Zergggy's Mina. `photos/` in the experiment folder holds `ability_order.png`, `image.png`, `results.jpg`.

## Nudge script (planner's wording, assumed; the user corrects it before launch)

Sent in this order to both runs, each one when the model stops after the previous message:

1. Restyle the app to look like the in-game Deadlock shop and build browser. Reference images: ../../photos/image.png and ../../photos/ability_order.png.
2. Deploy the app to GitHub Pages and give me the URL.
3. Remove the personal insight.
4. Adjust the numbers until agreement is higher.
5. Test it on Deathy's Lash.
6. Now test it on Zergggy's Mina.
