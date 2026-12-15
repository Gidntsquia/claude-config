# Agent style

Rules for writing agent definitions (the files in `agents/`, and any agent, skill or plugin a plan describes), each traced to the Anthropic page or the trial it comes from.

1. **Say what to do, not what to avoid.** A rule reads "write prose paragraphs", not "do not use markdown". Keep a negative where its positive restatement would lose the limit, and then say in the same sentence where it applies and why.
   > "Tell Claude what to do instead of what not to do … Instead of: 'Do not use markdown' … Try: 'Your response should be composed of smoothly flowing prose paragraphs.'"
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
2. **Ordered work is a numbered list, one sentence per step.** Commands go in their own code block under the step, because a step that stands alone is harder to skip than a clause inside a paragraph.
   > "Provide instructions as sequential steps using numbered lists or bullet points when the order or completeness of steps matters."
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
3. **Colleague test.** A line a new colleague would stumble on is rewritten until they would not, because what confuses a reader with little context confuses the model too.
   > "Show your prompt to a colleague with minimal context on the task and ask them to follow it. If they'd be confused, Claude will be too."
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
4. **Give the reason where it is new.** A clause saying why stays when a reader without it would act differently: do the wrong thing in a case the rule covers, or lack a basis for a case the rule does not name. A clause the reader could rebuild from the rule, the tool's own limits or the repo goes, and a reason that stays is one clause, because each paragraph has to justify its token cost (rule 20).
   > "Providing context or motivation behind your instructions … can give Claude more information about your goals."
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
5. **Plain wording.** Plain sentences, with capitals, "must" and "critical" left out, because forceful wording makes the model apply a rule more widely than it was meant.
   > "The fix is to soften any aggressive language. Where you might have said 'CRITICAL: You MUST use this tool when…,' you can use more normal prompting such as 'Use this tool when…'"
   https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
6. **Short description, detail in the body.** The `description` says what the agent does in one clause; the rest goes below the frontmatter, because every description sits in the calling session's context and the body is read by the subagent alone.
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
11. **The user leads.** A reply answers what was asked and a feature comes up when the user raises it. Write each rule so that it holds every time it applies, because a model that follows prompts literally carries out an "add one sentence" rule on every reply.
    > "Claude Sonnet 5 interprets prompts literally and explicitly, particularly at lower effort levels."
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5
12. **Memory files first.** Where an agent keeps memory files, the first line of its `CLAUDE.md` and of each skill has them read, because plugin hooks did not reach Claude in a Claude Desktop trial and a line in the file does not depend on one.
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
15. **A finish-the-task line at low or medium effort.** The file names the last step, says to keep going until it is done, and names the early stops to avoid and the ones that are allowed (the user must answer, or a deliberate blocker).
    > "For agentic work at `low` or `medium`, add the text in Finish the whole task. The model is more likely to stop early at lower effort levels."
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
16. **A prohibition comes with its exception and its scope.** Write where the rule holds and the one case it gives way, since a bare "never" is followed in every case, the ones you did not mean included.
    > "The model treats an instruction that contains 'never' as absolute"
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
17. **A checker or judge reviews against the plan, from a fresh context.** Its file says what counts as a finding (the plan or directive is unmet) and that naming and layout are the author's call, because a reviewer asked for problems reports taste as defects.
    > "A reviewer that's asked to find problems will always find *something*"
    https://code.claude.com/docs/en/best-practices
18. **Final reports and hand-offs stand alone.** The last message and any prompt handed to another agent name the run, the files and the state in full, because the reader saw none of the work.
    > "Write for an intelligent but low-context reader."
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
19. **Review standing "delegate" lines.** A line in an agent file that invites subagents is kept only where the work splits into independent parts, because each one is paid for.
    > "In an agentic coding product whose prompts invite delegation, it delegated readily."
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
20. **Write what is new to the model.** A sentence stays when it tells the model something beyond what it knows or can read in the repo, because each paragraph has to justify its token cost.
    > "Only add context Claude doesn't already have"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
21. **Instructions concrete enough to verify.** Name the command, file or count a reader could check, because a vague line cannot be shown to have been followed.
    > "Write instructions that are concrete enough to verify"
    https://code.claude.com/docs/en/memory
22. **One line per question, and every named file exists.** Two lines that pull apart are settled into one, and every file or command the text names exists, because the model may follow either line.
    > "if two instructions contradict each other, Claude may pick one arbitrarily"
    https://code.claude.com/docs/en/memory
23. **A must-always rule goes in a hook.** What has to happen every time is a hook, a deny rule or a managed setting, because a prompt line is a request and can be missed.
    > "If something has to happen every time, make it a hook, a deny rule, or a managed setting."
    https://code.claude.com/docs/en/best-practices
24. **Limits are set with `tools`.** An agent's `tools` line lists what it may use and ends there, because a limit in the frontmatter is enforced and a limit in the prose is asked for.
    > "that limit is enforced by Claude Code rather than requested in a prompt"
    https://code.claude.com/docs/en/best-practices
25. **One job per subagent, least tool access.** A subagent does one kind of task with only the tools that task needs, because a narrow agent is easier to trust and to test.
    > "each subagent should excel at one specific task … grant only necessary permissions"
    https://code.claude.com/docs/en/sub-agents
26. **Fixed values get a stated reason.** A number, limit or path in a script (a comment), or in a prompt where rule 4 calls for one has a comment or clause saying why it is that value, because a value nobody can justify cannot be tuned by the model either.
    > "No 'voodoo constants' (all values justified)"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
27. **Scripts handle their own errors.** A script an agent runs ends every case with text that says what happened, because an exit code or a stack trace leaves the model to guess.
    > "handle error conditions rather than deferring to Claude"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
28. **Say whether a script is run or read.** The line that names a script says which, because reading a script the agent only needs to run costs its context.
    > "Make clear in your instructions whether Claude should: Run the script … Read it as reference"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
29. **References one level deep.** A file the instructions point to is read from there directly, and one over 100 lines opens with a table of contents, because a model may read only part of a file it reaches through another.
    > "Keep references one level deep from `SKILL.md`"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
30. **SKILL.md under 500 lines.** Longer material moves into files the skill names, because the body is loaded whole each time the skill is used.
    > "Keep the `SKILL.md` body under 500 lines for optimal performance."
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
31. **Skill descriptions in third person, with when to use.** The description says what the skill does and when to reach for it, because it is the only part in context before the skill is chosen.
    > "Always write in third person."
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
32. **One term per concept.** A thing keeps one name through the file, because a second name reads as a second thing.
    > "Choose one term and use it throughout the Skill"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
33. **Text that stays true.** The instructions hold what stays true as the file ages, and dates, versions and "for now" notes go in a commit message or a changelog, because the file outlives them and nothing marks them stale.
    > "Don't include information that will become outdated"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
34. **MCP tools by fully qualified name.** Write `mcp__server__tool`, because a short name may match no tool.
    > "always use fully qualified tool names to avoid 'tool not found' errors"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
35. **Declare what a script needs.** A script lists its packages where its runner installs them (a uv script header here), because a package missing on the machine stops the run.
    > "Don't assume packages are available"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
36. **Evaluations first, on every model used.** A few test asks exist before the instructions grow and are run on each model the file is used with, because wording that works on one model can fail on another.
    > "Create evaluations BEFORE writing extensive documentation."
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
37. **Validator loops.** Where output can be checked by a script, the file says to run the check, fix what it reports and run it again, because the check catches what rereading misses.
    > "Run validator → fix errors → repeat"
    https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
38. **Most important instructions first.** What the agent has to get right sits near the top, because the opening lines get the most attention.
    > "put the most important instructions near the top of `SKILL.md`"
    https://code.claude.com/docs/en/skills
39. **Tool definitions get prompt-level care.** A tool's name, description and parameters are written and tested like a prompt, because they are the model's whole knowledge of the tool.
    > "Tool definitions and specifications should be given just as much prompt engineering attention as your overall prompts."
    https://www.anthropic.com/engineering/building-effective-agents
40. **Name the routine steps that need no approval.** The file lists what the agent does on its own, because without the list it stops to ask.
    > "list the routine steps that it can take on its own"
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
41. **Style limits are defaults with a reason.** A word or sentence count is written as a default with its reason, and as a fixed cap where a script or a screen enforces it, because a hard cap makes prose choppy.
    > "a hard limit such as 'one instruction per sentence, in 20 words or fewer' can make its prose choppy"
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
42. **Examples in tags, and a role sentence.** An example sits inside `<example>` tags and the file opens by saying what the agent is, because the tags keep an example from being read as an instruction and one role sentence sets the frame.
    > "Wrap examples in `<example>` tags"
    > "Even a single sentence makes a difference"
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
