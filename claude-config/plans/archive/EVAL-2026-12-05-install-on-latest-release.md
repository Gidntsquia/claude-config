# Eval — 2026-12-05 — This PC's claude-config install is on the latest release (v1.3.1) and says so
Verdict: ship
phone path

## Fix next
Nothing blocks shipping.

## Criteria
- [x] Done 1 / R1–R2 — PASS — claude-config.json `"version": "1.3.1"`; pyproject `version = "1.3.1"`; uv.lock claude-config entry 1.3.1.
- [x] Done 1 / R3–R4 — PASS — fa4d6b2 touches only CHANGELOG.md, pyproject.toml, uv.lock; `## main...origin/main [ahead 1]`; 14 tags, none new; v1.3.1 ancestor rc=0; `test/run` → `PASS 557 tests` (9 skipped).
- [x] Done 2 / R5–R6 — PASS — `plans/phone/r58/01b-planner-start-p1.png 780x1688`, `-p2.png 780x172`; user: "Works". `claude mcp list` → run-agent ✔ Connected; only the three R5 files differ from v1.3.1. (The planner, asked 5 s after starting, said the run-agent server was "still connecting"; researcher listed.)
- [x] Done 3 / R5 — PASS — `plans/phone/r58/03b-handoff-p1.png 780x1688`, `-p2.png 780x76`: the planner's pane now runs @worker, which built hello.txt; user: "Works".
- [x] Done 4 / R5 — PASS — same picture as Done 2: squid line `st2 | Fable 5.2 | 5h 30%`; user: "Works".
- [x] Done 5 / R7 — PASS — `.pre-link` path absent; `./install.sh --check` rc=0, 0 WARN, last line `all checks passed`.
- [x] Done 5 / R8–R9 — PASS — UPDATE-REPORT.md 11 lines with every R9 item; `plans/phone/r58/02-update-report.png 780x1688`.
- [x] Ask — user: "Works" (asked on 02-update-report.png).

Notes: the first pictures (01-, 03-) showed Claude Code's folder-trust prompt in the scratch folders; I answered it in my own sessions and took them again. phone-shot.sh has no banner option, so the "REPORT A - 1 of 8" banner from EVAL_NOTES was not added.

## User said
- Desktop readiness question: "Denied by user"
- "Phone mlde"
