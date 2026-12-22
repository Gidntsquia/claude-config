# How other tools let a human OK an action their policy blocks
Answers: how Claude Code, Codex, Gemini CLI, Cursor, Cline, Roo, Copilot, OpenHands, Azure PIM, AWS TEAM, Teleport, CIBA approve a blocked action, how the agent is kept from approving itself, how approvals are scoped, what happens unattended.

Researched 2026-12-20, 4:18 PM ET, tier `external`.

## Agent tools
- Claude Code (code.claude.com/docs/en/permissions): prompt offers "Yes" (once), "Yes, and don't ask again for: <prefix>" (Bash: saved in `.claude/settings.local.json`; file edits: until session ends); offers only the one-time yes when it cannot show all a broader rule allows. Order deny, ask, allow; a hook's allow does not pass a deny/ask rule; exit 2 stops before rules. `permissions.denyInsteadOfPrompting` turns a prompt into a deny for unattended sessions.
- OpenAI Codex CLI: `approval_policy` `on-request`, `never`, `granular` (`untrusted` retired v0.149.0, Aug 2026); default for a git folder workspace-write plus on-request; `approvals_reviewer = "auto_review"` puts a reviewer agent first (critical denied, high needs user). TUI allowlist saves a `prefix_rule` to `~/.codex/rules/default.rules`; strictest match wins; docs say check a suggested prefix carefully (learn.chatgpt.com/docs/agent-approvals-security; developers.openai.com/codex/rules).
- Gemini CLI policy engine: `allow`/`deny`/`ask_user`, admin rules outrank user; "Allow for all future sessions" writes a lasting rule; non-interactive `ask_user` is "treated as `deny`" (geminicli.com/docs/reference/policy-engine/). Trusted folders dialog, saved in `~/.gemini/trustedFolders.json`.
- Cursor: run modes Auto-review, Allowlist, Run Everything; classifier blocks go to a user prompt; file deletion, outside-workspace files, `.git/hooks`, `.vscode` always ask (cursor.com/docs/reference/permissions).
- Cline v3.35: auto-approve on by default; the model sets `requires_approval` itself (judges itself). Roo Code `allowedMaxRequests` stops auto-approving after N.
- GitHub Copilot coding agent: firewall allowlist set by owners/admins, agent cannot change it; a blocked request adds a warning with host and command to the PR; workflows wait for "Approve and run workflows" by a user with write access; the requester cannot approve their own PR.
- OpenHands: `AlwaysConfirm`, `NeverConfirm`, `ConfirmRisky` (default HIGH); each action confirmed on its own.

## Access tools
- Azure PIM: just-in-time, time-bound activation up to an admin maximum, justification, optional MFA and named approvers, every activation in the audit history.
- AWS TEAM: time-set request with justification, approver review, access "automatically removed" at expiry, logs tie justification to actions.
- Teleport Access Requests: time-limited; "users cannot approve their own requests"; dual authorization possible; CLI in every edition.
- CIBA (OpenID): request on one device, approval on another (phone); `binding_message` on both; `auth_req_id` single-use, expires.

## Findings
- Self-approval: every tool puts the approval where the model cannot write (a keypress in the TUI/IDE, another person's click, admin settings). Codex/Cursor reviewers can deny or escalate, never approve the high-risk case alone. No product uses a signed token. Cline is the exception (model judges itself).
- Scope: once per call (Claude Code "Yes", OpenHands); a prefix saved for good (Claude Code, Codex, Gemini); file edits for the session (Claude Code); a time box capped by the admin and removed on its own (PIM, TEAM, Teleport). Docs warn against broad scopes. Researcher's pick: once per action for protected-file edits, a short time box for cap overruns.
- For a local hook in tmux panes: (1) `permissionDecision: "ask"` for one call, attended; (2) PIM/TEAM/Teleport pattern as the terminal command: a justification and an expiry in minutes, for one rule or command, logged (close to `guard allow`, narrowed); (3) unattended: deny, write what was blocked and the exact command that approves it, user approves from outside later (Gemini, Claude Code `denyInsteadOfPrompting` and `-p`, Copilot PR warning).

unverified: OpenHands confirmation-mode how-to page (404); CLI flags from a mirrored docs PR only.
