I ran one worker start on a copy of your real launch counts, reading your real session records.

| Past days with a launch count | Totals file |
|---|---|
| 20 in December | all 20 saved, with real numbers |
| 7 in November | saved, but they read zero: the session records are already gone |
| 15 in November, old test projects | none: no session records left |

It took about a minute, in the background, and happens once.

**Still yours to do:** your own settings delete session records after 30 days. Add this line to `~/.claude/settings.json`; I cannot edit that file:

`"cleanupPeriodDays": 3650,`
