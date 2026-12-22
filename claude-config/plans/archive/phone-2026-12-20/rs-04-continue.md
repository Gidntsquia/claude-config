From the same test run:

| Session state after it reopens | What the restore did | Line ends |
|---|---|---|
| Cut off mid-task, box empty | typed Continue | `, continued` |
| Showed "Resume from summary" | pressed Enter, then typed Continue | `, continued` |
| Menu still there after Enter | pressed 1, then Continue | `, continued` |
| Menu never went away | nothing more | `blocked on the summary menu` |
| You had typed into the box | typed nothing | no ending |
| Busy for over a minute | typed nothing | `, mid-task, not continued` |

- The worker's run with real Claudes ended `, continued`, with a new Continue turn in that session's history, and none for the session with text in its box.
- The summary menu has never been seen with a real Claude since Dec 12; the test draws it from that day's capture.
