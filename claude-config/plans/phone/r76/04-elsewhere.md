I added one line to one file in each part, then ran plain `test/run`. Each was done twice; the slower time is shown. All runs passed.

| Over 2 seconds | Time |
|---|---|
| The test runner itself | 14.4 s |
| Phone pictures | 7.0 s |
| Windows window tools | 6.0 s |
| run-agent | 4.4 s |
| restore-sessions | 3.2 s |
| report-writer | 3.2 s |
| assistant | 3.2 s |
| Agent files (worker.md) | 3.1 s, then 1.7 s |

| Under 2 seconds | Time |
|---|---|
| test-speedup | 1.9 s |
| judge-loop | 1.9 s |
| Usage guard | 1.8 s |
| helper | 1.5 s |
| Status line | 1.3 s |
| autopilot | 1.0 s |
| Writing skills | 1.0 s |
| Installer | 0.6 s |
| weekly-roundup | 0.4 s |
| Update guide | 0.4 s |
