# How other tools protect their guardrails and let the owner change them
Answers: how Claude Code, Codex, Cursor, Copilot, Gemini CLI stop an agent editing its own guardrails, path checks vs command-text matching, whether any block reads, how owners change or test a guardrail safely (dry-run, fail open).

Researched 2026-12-20, 4:18 PM ET, tier `external`.

## Tools
- Claude Code protected paths (code.claude.com/docs/en/permission-modes): writes to `.git`, `.claude`, `.vscode`, `.husky`, `.bashrc`, `.mcp.json`, `.claude.json`, any `--settings` file are prompted in default/acceptEdits, go to the classifier in auto mode, denied in dontAsk, allowed in bypassPermissions; no allow rule pre-approves them; writes only, reads not restricted.
- Claude Code checks Bash `>`/`>>` and `tee` targets and the paths of `cat`, `sed`, `head`, `tail`, `tee` against rules: the path decides, not command text; docs call argument-matching Bash patterns "fragile" (code.claude.com/docs/en/permissions).
- Claude Code hooks: exit 2 blocks; other failures let the call through unless `onFailure: "block"` (v2.1.295+); `disableAllHooks: true`, also per run via `--settings`; `allowManagedHooksOnly`; file watcher picks up hook edits (code.claude.com/docs/en/hooks). Managed settings outrank user and project; a deny anywhere cannot be overridden.
- OpenAI Codex `:workspace` sandbox: writes inside the workspace, `.git`, `.agents`, `.codex`, `.aws` read-only unless explicitly overridden; admin `requirements.toml`; OS-level, path-based; reads not blocked (learn.chatgpt.com/docs/permissions.md; openai.com/index/inside-the-codex-sandbox/).
- Cursor: `.cursor` directory and External-File protection need approval; dotfile protection "can not be disabled" (Feb 2026 forum); writes only, not reads; reportedly misses `rm` in the terminal (search summaries).
- GitHub Copilot coding agent: runs in Actions; workflows need "Approve and run workflows" by a user with write access; firewall changed in repo settings; guardrails live outside the agent's checkout (docs.github.com, search summaries).
- Gemini CLI: TOML policy engine in tiers, admin rules in `/etc/gemini-cli/policies` outrank user rules; owner edits system files the agent cannot write (geminicli.com/docs/reference/policy-engine/).

## Changing or testing a guardrail safely
- OPA Gatekeeper `enforcementAction`: `deny` (default), `dryrun` (violations recorded only), `warn` (allowed with a warning); docs advise deploying in dryrun, reviewing, then enforcing (open-policy-agent.github.io/gatekeeper/website/docs/violations/).
- Kubernetes admission webhooks: `failurePolicy` Ignore (fail open) or Fail; good-practices headings "Fail open and validate the final state", "Prevent your webhook from triggering itself", "Test webhooks in staging environments" (kubernetes.io; body not read).
- Claude Code hooks fail open by default. Codex, Gemini and Claude Code managed settings keep the guardrail where the agent cannot write it; only the owner changes it.
- Researcher's pick: a warn/dry-run mode for new or changed rules, and fail open on a crash while keeping explicit denies.

## What counts as tampering
Every tool checked decides by the resolved path a write reaches; none blocks reads of its own config (Claude Code and Codex protected paths are write-only; Cursor "is not restricting reads"). Reads are blocked only by explicit user `Read()` deny rules for secrets. Text matching is documented as bypassable and over-broad. Researcher's pick: path-based write checks only.

unverified: Backslash Security write-up on bypassing Cursor's text denylist (HTTP 403).
