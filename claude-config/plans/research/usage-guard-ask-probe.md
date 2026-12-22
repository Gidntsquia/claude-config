# Does a hook's "ask" reach the user in a worker session, and what if nobody is there
Answers: does permissionDecision ask show a prompt in a claude --agent session in auto mode and in subagents, does it time out, denyInsteadOfPrompting per session, how to tell attended from unattended workers, Remote Control approvals.

Probed 2026-12-20, 4:29-4:36 PM ET, Claude Code 2.1.353, scratch `--settings` hooks in a separate tmux server (`tmux -L ccprobe`), killed after. Files: /tmp/claude-1000/s/717220657436/scratchpad/probe/.

## Prompt in an agent session
An interactive `claude --agent probe` session in auto mode drew Claude Code's own prompt for a hook `ask`: "Hook PreToolUse:Bash requires confirmation for this command: │ PROBE: guard wants your OK [settings] … Do you want to proceed? 1. Yes 2. No". The classifier did not decide it. Hook input carried `permission_mode:"auto"`, `agent_type`.

## Subagents
The hook fires in a subagent with `agent_type:"general-purpose"` and an `agent_id`; its `ask` became a prompt owned by the main session (`permission_prompt` notification 6 s later). That run was in manual mode; a subagent in auto mode was not probed.

## Remote Control
The probe sessions connected to Remote Control by themselves. In the first probe the prompt was answered 22 s after it appeared with no keys sent to the pane: the transcript holds a `RemoteControlInput` record at 4:30:33 PM ET (transcript 8a36434c-592f-4144-b102-71ecef0bb4ec.jsonl). So an `ask` can be approved from claude.ai or the phone; who answered is unknown.

## Protected-path edit
An Edit of a scratch `.claude/settings.json` in auto mode was not denied by the classifier first; the hook ran. Invalid settings content is refused earlier by validation, before the hook.

## No timeout
A pending prompt still waited at 5:00 (4:31:20 → 4:36:20), one `permission_prompt` notification only. `dialogExpiry` (default 5m) covers only dialogs forwarded to Remote Control or SDK hosts; `askUserQuestionTimeout` only AskUserQuestion.

## Notification hook
`permission_prompt` fires about 6 s after the last keystroke; `idle_prompt` about 60 s after a turn ends. Exit code ignored: it cannot answer a prompt. PermissionRequest can return allow/deny.

## denyInsteadOfPrompting
`permissions.denyInsteadOfPrompting` (v2.1.319+): "denies a tool call that would otherwise wait on a prompt, and the turn continues"; settable in user or managed settings and `--settings`, not by a repository; applies to subagents. Probe: `--settings '{"permissions":{"denyInsteadOfPrompting":true}}'` turned the hook's `ask` into a deny for that session; Claude read "... this session has no approval surface ... Tell the user what was blocked and why you needed it, then continue with the parts of the task that do not require approval", plus the hook's `permissionDecisionReason`. It also drops AskUserQuestion and plan mode. For `-p`: `--permission-prompts none` (settings-reference#permissions-denyinsteadofprompting).

## Attended vs unattended
Hook input has no "user present" field. run-agent wraps both now-runs (panes.sh:53-57 `wrap_claude`) and scheduled runs (runner.sh:22-32 `wrap_recorded`) the same way (`RUN_AGENT_FROM`, `WORKER_ENV`); a fired job moves to `~/.claude/run-agent/done/<id>`. Others decide at launch (Gemini non-interactive ask→deny; Claude Code `-p`, `--permission-prompts none`, denyInsteadOfPrompting). Researcher's pick: run-agent's scheduled path adds `--settings '{"permissions":{"denyInsteadOfPrompting":true}}'` and an env marker such as `RUN_AGENT_SCHEDULED=1`; the guard keeps returning `ask`, and its reason names the exact approve command for the worker to copy into WORKER_NOTES and carry on.
