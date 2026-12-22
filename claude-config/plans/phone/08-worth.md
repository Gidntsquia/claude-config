1. A launch you approve may go uncounted when that launch ends with an error, because the guard only hears about commands that end well. The worker flagged this and I could not try it without a real session. It would make the day's count read a little low.
2. If a session's very first launch is on Opus and you approve it, the day's count goes up but the launch plan does not. The worker then gets one launch more than it planned. Small.
3. In your own settings, the guard is not told about finished edits. Your Yes to an edit works but is not logged, so January's audit would miss it. To fix it, change `Bash|Monitor` under `PostToolUse` to `Bash|Monitor|Edit|Write|NotebookEdit|MultiEdit`.
4. Earlier workers left two test terminals open (`gpane`, `ugpane`) and two copies of your Claude login under `/tmp`. I left them alone.
5. Not tried: a real scheduled run, and a worker booking itself for 12:05 AM. The first of each will settle it.
