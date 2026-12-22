# Booking a worker after midnight at the guard's cap
Answers: which worker.md lines stop an after-midnight booking at the daily launch cap, which at value to use, when the guard's count resets, whether tests pin the wording, autoContinueAtUsageLimit for workers.

Researched 2026-12-20, 4:30 PM ET, tier `repo`.

## worker.md lines
- :105 "A line starting `blocked by usage-guard:` is final for that command: do not reword it, wrap it in a script, schedule it for later or look for another route to the same launch".
- :111-112 "write in `plans/WORKER_NOTES.md` what the cap stopped and what you ran in its place, and carry on; the cap is not lifted for you and you do not ask for that".
- :145-150 waiting rule "When every unmet criterion only needs time (a scrape, a long run, a rate that settles later)", `at = in <minutes + 5> min`; no mention of the cap.
- :152-169 handoff only after "A user message beginning `[Usage limit reached;`".
- :19 a relaunched worker reads `## Stopped at usage limit` first; `## Waiting` is read first only because :150 says so.

## Tests
No test pins this wording (grep in test/ for "schedule it for later", "only needs time", "Usage limit reached;", "## Waiting", "Stopped at usage limit": none). test/agents.bats:23 checks every file, script, run-agent option, MCP tool and agent worker.md names exists. Nothing in wiki/ quotes these lines.

## The at value
A bare clock "12:05am" becomes its next occurrence (`clock_epoch`, time_words.py:106-116), right whether booked before or after midnight; "tomorrow 12:05am" fires a day late if booked after midnight. Times are ET (common.sh:56 `TZ=EST5EDT`). Unverified: that the MCP tool's `at` goes through `read_at` like the CLI words (inferred from worker.md already passing `in <n> min`).

## Reset
The guard's count resets at 00:00 ET: `<slug>/<YYYY-MM-DD>.count` with the date from `ZoneInfo("America/New_York")` (usage_guard.py:54-59, 102, 109, 449-454, 501); `.dispatched` resets too. The relaunched worker's SessionStart line reads `usage-guard: 0/30 launches already used today for <slug>, 30 left` unless other sessions launched after midnight.

## autoContinueAtUsageLimit
run-agent does not set it; settings.json:223 already sets `"autoContinueAtUsageLimit": false` for every session. It covers only claude.ai usage limits, not the guard's cap (code.claude.com/docs/en/interactive-mode#wait-for-a-usage-limit-to-reset).

## Smallest change
Rewrite :105 to forbid scheduling only the blocked command; add to the guard paragraph: at 0 left with no no-claude check and nothing else buildable, write `## Waiting — <time> ET` (what the cap stopped, which criteria the new worker settles, the `run` call in full, fire time), call `mcp__run-agent__run` (agent `worker`, this session's prompt, `at = "12:05am"`, model, effort), end with the `scheduled #N:` line. :111-112 "and carry on" → "and carry on while launches are left". :145 gains "(the daily launch cap included, at = `12:05am`)"; :19 names `## Waiting` beside `## Stopped at usage limit`.
