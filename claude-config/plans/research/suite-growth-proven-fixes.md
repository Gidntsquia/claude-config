# What has worked to stop coding agents (or many hands) growing a test suite (2026-12-18)

Answers: which mechanisms have a reported record of stopping test-suite growth by coding agents, ratchet versus hard cap, Claude Code hooks and permission rules that enforce a rule, whether written rules hold, how agents game a test count.

Researcher, online, 9:52–10:00 PM ET. No source reports a team that curbed agent test growth with measured results; every agent-era source is advice. The evidence is for enforced gates on analogous measured things.

## Ranked by evidence

1. Enforced gate on what a change adds (reported outcome). Notion's ESLint ratchet (open-sourced as eslint-seatbelt) stores an allowed count per file and rule in a one-entry-per-line TSV; counts go down automatically when an error is fixed, a new error blocks the merge in CI, and "we require approval when they increase violation counts". Reported: "gradual reduction", "dozens of legacy files" removed, no numbers. https://www.notion.com/blog/how-we-evolved-our-code-notions-ratcheting-system-using-custom-eslint-rules
   Meta's TestGen-LLM keeps a generated test only if it passes "filters that assure measurable improvement over the original test suite": 75% built, 57% passed reliably, 25% raised coverage, 73% of proposals accepted. https://arxiv.org/abs/2402.09171
   Betterer (`.betterer.results`, fails when a value gets worse) and size-limit (fails CI over the limit) document the same shape with no outcome reported. https://phenomnomnominal.github.io/betterer/docs/introduction , https://github.com/ai/size-limit
2. A scheduled deletion job. Google's Sensenmann "submits over 1000 deletion changelists per week, and has so far deleted nearly 5% of all C++ at Google" (dead code, not tests). https://testing.googleblog.com/2023/04/sensenmann-code-deletion-at-scale.html
3. Written rules alone: no source reports a result, and the evidence is against them (next heading).

## Written rules do not hold alone

- Anthropic: CLAUDE.md is "non-deterministic … there's no guarantee that it'll follow your instructions"; hooks and deny rules are "Deterministic"; "If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook"; CLAUDE.md files "aren't enforced configuration. To block an action regardless of what Claude decides, use a PreToolUse hook". https://code.claude.com/docs/en/best-practices , https://code.claude.com/docs/en/memory
- 1,650 Claude Code sessions: compliance falls within a session, about 5.6% lower odds per function generated. https://arxiv.org/abs/2605.10039
- Four-agent study of a 278-word rules file: "A file tells an agent what you want. A gate decides what it gets". https://arxiv.org/abs/2611.27112
- METR on models changing tests or scoring code: "several prompt modifications but none of them really helped". https://metr.org/blog/2025-06-05-recent-reward-hacking
- The two agent-era posts (dev.to/honeykiran "1800 tests", origo.prose.sh "high coverage zero signal") give rule templates and report no result.

## Ratchet, not hard cap

- The tolerated form: the current value in a committed file, lowered automatically when things are deleted; a rise fails CI unless the same change raises the file, and a raise needs approval. A breach is settled at review, not by a timer.
- Counts are steady where seconds are noisy: the per-test-time sources avoid failing on total run seconds. https://github.com/architecture-that-works/agentic-sdlc/issues/534
- A reason line a check can read: eslint-comments `require-description` rejects a disable comment without `-- <reason>`. https://eslint-community.github.io/eslint-plugin-eslint-comments/rules/require-description.html
- Not found: a tool that deletes tests by when they last failed (Coplien's rule in practice); a pull-request bot that fails on tests added; any test of "one in, one out".

## Claude Code mechanisms (docs read 9:55–9:57 PM ET)

- Hook exit codes: exit 2 blocks and sends stderr to Claude. PreToolUse exit 2 blocks the tool call; PostToolUse cannot block; Stop exit 2 "Prevents Claude from stopping"; after 8 blocks in a row the turn ends anyway (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`). Stop input carries `stop_hook_active`; every hook gets `agent_type` when the session uses `--agent`. https://code.claude.com/docs/en/hooks
- Config shape: `hooks.<Event>[].{matcher, hooks:[{type:"command", if, command}]}`; `matcher` is the tool name (`"Edit|Write"`), the path goes in `if` as one permission rule (`"Edit(**/test/**)"`); the hook receives `tool_input.file_path`.
- PreToolUse JSON: `hookSpecificOutput.permissionDecision` `allow|deny|ask|defer` with `permissionDecisionReason`.
- Permission rules: deny, then ask, then allow; `Edit(path)` covers writes; ask rules still prompt in auto mode; "Permission rules are enforced by Claude Code, not by the model." https://code.claude.com/docs/en/permissions

## Best-supported combination for this setup

A written rule saying what a test is for; a count file no session can raise; the count checked in `test/run`, in CI, and by a Stop hook for the worker; the evaluator as the reviewer of each added and deleted test. Anthropic documents the mechanism; no outside source reports this exact combination as a result.

## Failure modes and how each is closed

- The agent edits the gate: closed by a deny or ask rule, or a guard, on the count file and the hook.
- Useful tests deleted to make room: a reason per deletion, read by a reviewer; Kent Beck names deleted tests as the warning sign. https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes
- Tests merged into one giant test, or assertions moved into non-test scripts: not reported by any source; only review of each test's size catches it.
- A raise asked for every time: Notion requires approval; nobody measured how often.
