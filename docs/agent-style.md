# Agent style

Rules for writing agent definitions (the files in `agents/`, and any agent, skill or plugin a plan describes), each traced to the Anthropic page or the trial it comes from.

1. **Say what to do, not what to avoid.** A rule reads "write prose paragraphs", not "do not use markdown".
   > "Tell Claude what to do instead of what not to do … Instead of: 'Do not use markdown' … Try: 'Your response should be composed of smoothly flowing prose paragraphs.'"
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
2. **Ordered work is a numbered list, one sentence per step.** Commands go in their own code block under the step.
   > "Provide instructions as sequential steps using numbered lists or bullet points when the order or completeness of steps matters."
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
3. **Colleague test.** A line a new colleague would stumble on is rewritten until they would not.
   > "Show your prompt to a colleague with minimal context on the task and ask them to follow it. If they'd be confused, Claude will be too."
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
4. **Give the reason with the rule.** One clause saying why is enough.
   > "Providing context or motivation behind your instructions … can give Claude more information about your goals."
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
5. **Plain wording.** Plain sentences, with capitals, "must" and "critical" left out.
   > "The fix is to soften any aggressive language. Where you might have said 'CRITICAL: You MUST use this tool when…,' you can use more normal prompting such as 'Use this tool when…'"
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
6. **Short description, detail in the body.** The `description` says what the agent does in one clause; the rest goes below the frontmatter.
   > "Trim the `description` fields of your subagents, and move detail into each subagent's system prompt"
   https://code.claude.com/docs/en/sub-agents
7. **The launch command is for people.** `claude --agent …` lives in the READMEs; the agent reads its own file only after it has been launched.
   > "Longer files consume more context and reduce adherence."
   https://code.claude.com/docs/en/memory
8. **One place per rule.** Each rule is stated once, where it applies, so the file stays short enough to be followed.
   > "Longer files consume more context and reduce adherence."
   https://code.claude.com/docs/en/memory
9. **Documented frontmatter only.** Fields are from the sub-agents reference (name, description, tools, model, effort, permissionMode, color, …).
   > "Claude Code ignores a field it doesn't recognize without reporting an error."
   https://code.claude.com/docs/en/sub-agents
10. **Named defaults with an escape hatch.** Write a format as a default the model may depart from for a reason, and keep a fixed format only where it is fragile or a script checks it, because rigid sections fit some inputs badly.
    > "Match the level of specificity to the task's fragility and variability."
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
11. **The user leads.** A reply answers what was asked and a feature comes up when the user raises it, with no say-once rules or state counters, because a model that follows prompts literally carries out an "add one sentence" rule every time.
    > "Claude Sonnet 5 interprets prompts literally and explicitly, particularly at lower effort levels."
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5
12. **Memory files first.** Where an agent keeps memory files, the first line of its `CLAUDE.md` and of each skill has them read, because plugin hooks did not reach Claude in a Claude Desktop trial (7.37095.0, November 2026) and a line in the file does not depend on one.
13. **Token-lean memory.** Give each memory file a size limit (tokens counted as characters / 4) and keep in `CLAUDE.md` only what every session needs, because whatever loads each session is paid for in every one.
    > "Longer files consume more context and reduce adherence."
    https://code.claude.com/docs/en/memory
14. **State `effort` in every agent.** Opus and Sonnet agents whose work takes under 30 minutes get `medium`; a higher level is for a run measured longer than that, because a subagent on another model than the session's takes no level from the session.
    > "Start at `medium`, the default"
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
    > "over 30 minutes"
    https://platform.claude.com/docs/en/build-with-claude/effort
    > "set the `effort` field"
    https://code.claude.com/docs/en/sub-agents
15. **A finish-the-task line at low or medium effort.** The file names the last step and says the turn ends there and not before.
    > "The model is more likely to stop early at lower effort levels"
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
16. **A prohibition comes with its exception and its scope.** Write where the rule holds and the one case it gives way, since a bare "never" is followed in every case, the ones you did not mean included.
    > "The model treats an instruction that contains 'never' as absolute"
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
17. **A checker or judge reviews against the plan, from a fresh context, and skips style.** Its file says what counts as a finding (the plan or directive is not met) and that taste in naming or layout is not one.
    > "A reviewer that's asked to find problems will always find *something*"
    https://code.claude.com/docs/en/best-practices
18. **Final reports and hand-offs stand alone.** The last message and any prompt handed to another agent name the run, the files and the state in full, because the reader saw none of the work.
    > "Write for an intelligent but low-context reader."
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
19. **Review standing "delegate" lines.** A line in an agent file that invites subagents is kept only where the work splits into independent parts, because each one is paid for.
    > "In an agentic coding product whose prompts invite delegation, it delegated readily."
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
20. **Only write what the model can't know.** A sentence stays when the model could not know it or read it in the repo, because each paragraph has to justify its token cost.
    > "Only add context Claude doesn't already have"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
