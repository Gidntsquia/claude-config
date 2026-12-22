# What outside this repo uses its files, and what the last cleanup without a judged loop took
Answers: which other projects, systemd units and shell files import, run or link files of claude-config, so which paths, module names and functions must stay when its code is split or moved; which old autopilot runs exist; which environment switches are set anywhere; how long the Dec 16 cleanup took.

Found 2026-12-19, 12:47 ET, by a researcher, by grep and reading. Paths are under `/home/jaxon/files` unless they start with `/` or `~`. AEE = `agent-eval-experiment`.

## Names that must stay reachable when a file is split

- **check.py** (agents/evals/report-writer/): run as `python3 -I check.py <dir> --data <dir> --mode phone --prose` (AEE/report-writer/lib.py:12, :109, gather_natural.py:17, :29); never without `--prose`. Also imported: AEE/report-writer/lib.py:194-212 uses `fails`, `out_lines` (module lists it clears) and `check_numbers_match_sources(numbers, data, rdir)`; assistant-agent/tests/agent-style-check.sh:9, :74-85 loads it by path and uses `NUM_RE`, `AI_TELLS`, `INFLATED_RE`. So the audit's one Results object may not replace `fails` and `out_lines` unless both names stay.
- **build.py**: run as `python3 -I build.py <dir> --data <dir>` (AEE/report-writer/plant.py:16, :39), never imported.
- **gather_data.py**: loaded by file path, which does not put its folder on `sys.path`, so plain sibling imports fail there unless gather_data.py adds its own folder first: assistant-agent/scripts/tokens.py:34, :59, :171-173 (`PRICING`, `price_row(model, input, output, cache_read, cache_5m, cache_1h)`), base-context-cleanup/audit_context.py:49, :80-83 (`PRICING`; :1258 names `FABLE_INPUT_RATE`).
- **md2screens.py** loaded by path: rag-investigation/trial/write_report.py:24, :259. **evshow_noflash.py** loaded by path: AEE/evaluator/checks.py:456.
- **skills/run-agent/scripts/**: copied whole by AEE/worker/lib.py:19, :109; `jobs.py pending` and `jobs.py cancel <id>` are run by assistant-agent/tests/fake-env.sh:21-22 and tests/agent-replay/scenes/_lib.py:261, :279. The audit's plan to delete the `pending` command of jobs.py breaks these: keep it.

## Paths that may not move

- systemd links two unit files of this repo: skills/run-agent/run-agent-revive.service (runs `~/.claude/skills/run-agent/scripts/run-agent.sh --revive`) and wsl/terminal-volume.service.
- assistant-agent links to assistant/assistant.md, assistant/mcp/server.py and assistant/hooks/guard.py.
- helper-agent-building/demo/staleness.sh:7, :29, :40, :46 names helper-mcp/server.py (`--status`), helper-mcp/stamp-wiki, agents/worker.md and wiki/Workflow.md.
- agents/*.md are read by path in AEE (harness/core.py:13, :85, mcp/eval_mcp.py:13, planner/lib.py:159, worker/lib.py:190, :588, worker/finish5.py:49, evaluator/lib.py:99, evaluator/test_checks.py:271); the root CLAUDE.md by harness/core.py:158; the whole agents/ folder is copied by AEE/report-writer/lib.py:239, with docs/ai-tells.md and skills/write-readme/references/style.md by name (a missing one is skipped silently, :248-253).
- skills/write-report/SKILL.md: AEE/worker/cases/c17-report-loop/hidden/setup.py:6. install.sh `--terminal --sandbox-bridge` and `--check`: security-investigations/box/setup-box.sh:114-115. planner-mcp/catalog.py `build`, `notes`: printed instructions in rag-investigation/trial/write_planner_results.py:286-287. examples/first-project: helper-agent-building/examples/first-project/README.md:28.
- Installed tools used by name from other projects (`~/.claude/local-tools/<name>`, or local-tools/common/<name> in this repo): md2screens.py, phone-shot.sh, win.sh, screen-capture.sh, file-page.sh, win-app.sh, game-guard.sh, evshow_noflash.py; and ten listed at AEE/evaluator/lib.py:20: win.sh, winctl.ps1, evshow.sh, evshow_watch.py, screen-capture.sh, screen-capture.ps1, term-open.sh, term-close.sh, file-page.sh, md2html.py. Main callers of phone-shot.sh: deadlock-street-brawl-mod/scripts/report/main.ts:76 and nine scripts in rag-investigation/trial/; of win.sh: godot-test, video-editor, helper-agent-building.

## What has no caller outside

flash-test.sh, open-streak.sh, me-two-test.sh, bin/release/session-waits, bin/release/speed-screens, bin/archive/, docs/test-speed.md, skills/restore-sessions/evals/e2e.sh, agents/evals/report-writer/run.sh, make-fixture.sh, make_r5.py, golden/r5/A, golden/r5/B, cases/ of this repo, cards.mjs. (AEE deletes `golden` from a throwaway copy with errors ignored, so its absence is harmless.) ~/.bashrc, ~/.profile, ~/.tmux.conf and cron name no path of this repo.

## Old autopilot runs

Three finished, merged runs exist: mcps-assignment-creator/plans/auto/1206-ebd5, mcps-assignment-creator-2/plans/auto/1207-aa23, mcps-assignment-creator-3/plans/auto/1207-0a35. None has the `directions` field and none is unfinished. Removing autopilot.py:1323-1325 breaks `report --against` on 1206-ebd5: keep those 3 lines. The rest of the old-version support (:858-859, :1069-1075, :1693, :2217-2233, :2374-2375, :2627-2628) only serves going on with, or reporting again on, such a run itself: it can go.

## Environment switches

None of PLAYWRIGHT_DIR, AUTOPILOT_PROJECTS, AUTOPILOT_CHECK_TIMEOUT, RUN_AGENT_PROJECTS, ASSISTANT_*, EVSHOW_WT, EVSHOW_HIDE_DEBUG, EVSHOW_TEST_NOTOP, EVSHOW_LINGER_OUT, SCN_NO_KEYCHAIN is set in the shell files, the systemd units or the `env` block of ~/.claude/settings.json. So PLAYWRIGHT_DIR is not set on this machine: dropping the two project paths from phone-shot.mjs:14 needs it, or pictures fall back to Firefox.

## What the last cleanup without a judged loop took

The plan of 2026-12-16 in deadlock-street-brawl-mod: one worker session, 6 commits from 7:07 to 7:42 PM ET (35 minutes), 877 lines added and 564 removed apart from one bulk move; eval at 7:51 PM: ship, nothing to fix. It also held README, wiki and a release, so it is no pure cleanup. Cost not found.

## Unverified

Callers that build a path at run time, entries in ~/.claude.json naming repo paths (not read), and scripts in other projects that set one of the switches for a single command.
