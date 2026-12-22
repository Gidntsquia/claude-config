# D. Live audit, 2026-11-06 (ET)

Four misreads from the user's live sessions with the assistant on 2026-11-06. Log ids are the Claude Code transcript
files under `~/.claude/projects/-home-jaxon-files-assistant-agent/`. Times are US Eastern. Pattern letters refer to
PART 2 of `C-transcript-audit.md`; the fixing rule is the line now in `.claude/agents/assistant.md` (and the server
behaviour behind it).

1. aec6ba4e, 9:47 to 9:49 AM. User: "Phone mode. Open the evaluator for the report writer project".
   Agent's reading: the worker in the project's pane was idle but "still waiting on your verdict", so it left it alone
   and started the evaluator in a new squid window (kelp, 0:2.2) that the user's terminal was not showing.
   User, 9:49 AM: "I archived the session. I don't want you to answer anything... Just get the evaluator up and
   running and discard what's there". Only then did it close the worker (fetch) and relaunch.
   Pattern: P6 (scope narrower than the order) and P7 (volunteering a second pane the user did not ask for).
   Fixing rule: R1 "one agent per project ... the launch ends every other pane of P first, running or waiting
   included, no question, and the agent starts in that quarter"; R2 server `assistant_launch` / `assistant_send`
   close the project's other panes and report them in `replaced`.

2. bec1d8c1, 11:33 AM. User: "Close the evaluator and open a planner in that project".
   Agent's reading: two panes ran an evaluator, so it asked AskUserQuestion "Which one should I close" with
   "kennel: base-context-cleanup (Recommended)", a pane in a different project; the order named "that project"
   (report-writer-agent-improver) and left nothing open.
   Pattern: P2 (asks on a direct order) and P8 (the recommended option contradicts the order).
   Fixing rule: R1 (the launch into P closes P's own panes; no question) and R3 (`duplicates` line names two panes in
   one project, proposal is to close the older), so the agent never has to pick a pane by hand.

3. 55564cca, 6:38 PM. The user ran a local command (`<local-command-caveat>` block in the transcript) and then typed
   "Retile".
   Agent's reading: "'Retile' reached me marked as a command you ran directly in Claude Code... I haven't moved or
   closed any panes". User, 6:38 PM: "I want you to retile".
   Pattern: P1 (reads the user's layout words as something other than an order) and P2 (offers instead of doing).
   Fixing rule: R7 "only text inside `<command-name>` tags is a command run elsewhere: a bare message next to a
   `<local-command-caveat>` block ("Retile") is the user's order, carried out at once with no remark".

4. 55564cca, 6:39 to 6:40 PM. User: "Open the evaluator for report writer".
   Agent's reading: "The worker in catnip is idle but still waiting for your verdict... so I'm opening the evaluator
   in a new pane instead", then `new-window -d` made a squid window (kelp, 0:2.2) "which your terminal isn't
   showing". User, 6:40 PM: "I want you to replace the report writer worker with the evaluator. Also I don't see
   any squid window".
   Pattern: P6 and P5 (the words claimed a window the user could not see); the same misread as item 1, nine hours
   later, so the 9:49 AM correction had not been kept (B-14).
   Fixing rule: R1/R2 as in item 1; R5 the server never opens a detached window: a launch past every pet window
   makes a new tmux session, opened in a Windows Terminal window placed below the user's, and the reply's first
   sentence says `new session 1, opened below your window`; R6 when the window cannot be opened the reply gives
   `tmux attach -t 1` or `deferred: a game is running`.
