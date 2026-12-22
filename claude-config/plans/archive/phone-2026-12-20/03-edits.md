I added one line to one file, removed the stored results, ran plain `test/run`, and put the file back. Every run passed.

| Part | Last time | Now, all runs |
|---|---|---|
| The test runner (2 files) | 14.4 s | 1.3 to 1.6 s |
| Phone pictures (3 files) | 7.0 s | 1.8 to 2.5 s |
| Windows window tools (3 files) | 6.0 s | 1.7 to 2.2 s |
| run-agent (2 files) | 4.4 s | 1.7 to 2.3 s |
| restore-sessions (2 files) | 3.2 s | 1.5 to 1.9 s |
| report-writer (2 files) | 3.2 s | 1.5 to 1.8 s |
| assistant | 3.2 s | 1.4 s |
| Agent instructions (5 files) | 3.1 s | 1.3 to 2.1 s |
| Mac picture tool | not tried | 1.7 to 2.2 s |
| Everything else (10 files) | up to 1.9 s | 0.5 to 1.6 s |

The files that reached 2 seconds did so in slower spells of this machine; each of them also finished under 2 in other runs.
