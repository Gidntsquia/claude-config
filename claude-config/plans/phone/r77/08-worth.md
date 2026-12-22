1. A launch you approve with Yes is not counted. The count stayed at 11 after an approved launch, so the day's total reads too low. The worker's notes say it is caught later; it was not when I tried it.
2. Until you add `Edit|Write|NotebookEdit|MultiEdit` to the after-a-command (PostToolUse) guard entry in your own settings, a Yes to an edit works but is not logged as OK. January's audit would miss those.
3. For files in `~/.claude`, the worker's captures show Claude Code's own question, without the guard's reason. Small: Yes and No still work.
4. The worker left two test terminals open (`gpane`, `ugpane`) and two copies of your Claude login under `/tmp`. I left them alone. They are readable only by your account.
5. Not tried: a real scheduled run, or a worker booking itself for 12:05 AM. I used the same settings by hand. The next scheduled worker settles it.
