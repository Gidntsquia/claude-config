From the same test run:

| What happened in the pane | Line printed | A problem? |
|---|---|---|
| You typed "half a thought" into the box | `typed worker → 0:1.2` | No |
| You started a new worker there | `taken worker → 0:1.3, now worker: newcomer` | No |
| The pane is back at a shell with "No conversation found" | `not back: shell worker (No conversation found)` | Yes, the one real problem |

- "Back" now means Claude's own process file names the session and its pane, looked for every half second for up to 15 seconds, instead of reading the screen after a fixed 12-second wait.
- The worker reports the same three cases with real Claudes at about 2 PM.
