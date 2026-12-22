# What a worker session may not edit here, how the evaluator picks up a reminder, what installs on Windows, and the folder a session resumes in
Answers: which files the usage guard refuses a worker session and by which rule, whether a moved file stays refused, where in plans/PLAN.md a reminder for the evaluator must stand, whether install.sh links or copies on Windows, which cwd in a transcript is the session's folder.

Found 2026-12-19, 12:44-12:45 ET, by a researcher, by reading only. Line numbers are in hooks/usage-guard/usage_guard.py unless another file is named.

## What refuses an edit

The guard acts only in a session whose agent is `worker` and in that session's subagents. It has two rules, neither a judging check:

- **Path rule**, `protected()` :190-202, on the resolved real path: Edit, Write, NotebookEdit and Bash writers (rm, mv, cp onto it, `sed -i`, `git mv`, `git checkout`, :211-260).
- **Text rule**, `TAMPER` :42, applied at :322 and :327: any Bash command, even a read, whose text holds `.cache/claude-guard`, `claude-guard/`, `guard allow|revoke|recount`, `usage_guard.py` or `usage-guard/guard`. It also reads the first 200 lines of the scripts a command runs (shellscan.py:15, :501-521).

| File | Verdict |
|---|---|
| hooks/usage-guard/* (new files and test.sh.bak too) | refused by path, :193-195 |
| settings.json, any `.claude/settings.json` or `.claude/settings.local.json` | refused by path and by name, :196, :201-202 |
| agents/worker.md | refused by path, :197 |
| other agents/*.md, assistant/hooks/guard.py, test/run, a new folder under skills/ | editable |
| test/quick/hooks-missing.bats, test/quick/statusline.bats, test/machine/usage-guard-cases.bats | editable with the Edit tool; a Bash command carrying their guard text is refused (statusline.bats:111, usage-guard-cases.bats:27) |
| statusline.sh, install.sh | editable with the Edit tool; a Bash edit carrying statusline.sh:523 or install.sh:365, :369, :625 is refused |

- Moving a file out of hooks/usage-guard/, or moving agents/worker.md, is itself refused. A copy at another path, a git worktree included, is outside the path rule, but agents/worker.md:112 still says "The guard's files and settings are the user's to change, not yours".
- **Trap**: a worker can run statusline.sh and install.sh today because their guard text sits past line 200. If a split or a shortening brings it into the first 200 lines, running that script is refused. Inferred from shellscan.py, not tried.
- Unverified: whether the auto-mode check would refuse one of the editable files. One October note has it refusing Bash calls that touched settings.json; the December notes record one refusal, for an `rm -rf "$t"` (plans/WORKER_NOTES.md:65). One small early edit by the worker shows it.

## Where a reminder for the evaluator stands

- The evaluator reads the whole of `plans/PLAN.md` (agents/evaluator.md:33), rests its verdict on `## Done when`, the ask and what the user says now (:20, :34), and after "ship" shows one last card with what was pushed (:202). No line has it show leftover items, so the plan must say so itself.
- The reminder must ask for a card: "A path printed in the chat, or output pasted there, does not count as shown" (:88-89). It must say the items decide nothing: "A fix that works only after the user runs commands themselves counts as not working" (:58).
- The worker builds "what `plans/PLAN.md` specifies" (worker.md:10) and checks the Ask and the acceptance criteria (:32-33). So the items stay out of `## Ask`, `## Done when`, `## Requirements` and `## Acceptance criteria`, and stand as the last bullet of `## Facts`, which is no build list.
- Recommended wording: "For the evaluator only, not work for the worker: two items are left for the user to run. The worker does not run them, and they decide no check. After the verdict is carried out (after the "Shipped" card when shipping), the evaluator draws one more card titled "Left for you to do" from the file holding both items word for word with their commands, shows it, and runs none of them."

## install.sh on Windows Git Bash

It links, and copies only when the link fails (:51 sets `MSYS=winsymlinks:nativestrict`; `link()` :464-480 falls back to `cp -R` and prints "this Windows account cannot make symlinks; rerun install.sh after updates").

| Part | Unit linked | A new file inside it after `git pull` |
|---|---|---|
| skill folder (:544) | whole folder | live |
| agents/ (:522), when the user has no agents folder | whole folder | live |
| agents/, when they do (:527, :537) | each .md, plus the report-writer and evals folders | a new .md is not live |
| local-tools (:733) | each file | not live |
| statusline.sh (:594) | one file | its changes are live |

With the copy fallback nothing is live until install.sh runs again. A new skill folder always needs the installer. hooks/usage-guard is not installed on Windows. Read from code only.

## The folder a session resumes in

- `claude --resume <id>` works from any directory: https://code.claude.com/docs/en/sessions
- The session's own folder is the first `cwd`: of 569 transcripts 100 change `cwd`, and the transcript's folder name matches the first in 99 and the last in 81. The rule that fits all 100 is "the `cwd` whose encoded path equals the transcript's folder name" (the exception fits a `/cd` move).
- So skills/restore-sessions/scripts/plan.sh:166-169 (last `cwd`) is wrong and find-sessions.sh:66 is right. The effect is small: plan.sh's value only fills the "ended earlier" rows of the skipped list (:170, :354, :371).
