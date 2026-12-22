# Criteria as things to look out for, not hard rules: published guidance (2026-12-17)

Answers: what Anthropic and others say about an evaluator treating acceptance criteria as hard rules versus things to look out for, how to word it, and how to stay sceptical without being rigid.

Researcher run 2026-12-17, about 12:26–12:28 AM ET. Asked for by the user: "I think the evaluator tends to over focus on some of the criterion; the checks are sometimes meant to just be something to look out for instead of a hard rule, so it should be treated as such. Investigate and read Anthropic's guidance on this subject".

## Literal instruction following (Anthropic prompting docs)

- Opus 4.8: "Claude Opus 4.8 interprets prompts literally and explicitly, particularly at lower effort levels. It does not silently generalize an instruction from one item to another, and it does not infer requests you didn't make." Fix given: state the scope. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8
- Best practices (covers models up to Fable 5.2 and Opus 5.5): "Claude's latest models are trained for precise instruction following". "Providing context or motivation behind your instructions, such as explaining to Claude why such behavior is important, can give Claude more information about your goals"; "Claude can generalize from the explanation." https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Forceful wording: "The fix is to soften any aggressive language. Where you might have said 'CRITICAL: You MUST use this tool when...', you can use more normal prompting such as 'Use this tool when...'". Claude Code docs: "Current ones follow a plainly worded line, and piling on emphasis mostly makes Claude over-apply the rule. If it's a rule that can't bend, turn it into a hook or a deny rule." https://code.claude.com/docs/en/best-practices
- Opus 5: "Make routine judgment calls yourself, and check in only when different readings of the request would lead to materially different work."; extra verification instructions "cause over-verification". https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
- Reviewers go quiet under a bar: "When a review prompt says things such as 'only report high-severity issues,' 'be conservative,' or 'don't nitpick,' Claude Opus 4.8 might follow that instruction more faithfully … identify the bugs, and then not report findings it determines to be below your stated bar." Fix: "be concrete about what the reporting threshold is rather than using qualitative terms such as 'important'"; Opus 5 page: "ask it to report everything and filter in a separate pass instead."

## Checklists versus judgement in a grader

- "Demystifying evals for AI agents" (2026-01-09): "For tasks with multiple components, build in partial credit."; checking specific steps is "too rigid and results in overly brittle tests"; CORE-Bench used "rigid grading that penalized '96.12' when expecting '96.124991…'"; Opus 4.5 "'failed' the evaluation as written, but actually came up with a better solution for the user"; "agents regularly find valid approaches that eval designers didn't anticipate"; "Failures should seem fair". https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Harness-design post (2026-03-24): "Each criterion had a hard threshold, and if any one fell below it, the sprint failed" (the rigid end); "The wording of the criteria steered the generator in ways I didn't fully anticipate."; the evaluator "is worth the cost when the task sits beyond what the current model does reliably solo". https://www.anthropic.com/engineering/harness-design-long-running-apps
- Agent SDK blog (2025-09-29): "The best form of feedback is providing clearly defined rules for an output, then explaining which rules failed and why."; an LLM judging fuzzy rules "is generally not a very robust method". https://claude.com/blog/building-agents-with-the-claude-agent-sdk

## Fixating on the letter of a test

- "Claude can sometimes focus too heavily on making tests pass at the expense of more general solutions"; sample prompt: "Tests are there to verify correctness, not to define the solution." (prompting best practices)
- Constitution: rules "can lead to poor outcomes when followed rigidly in circumstances where they don't actually serve their goal."; "We generally favor cultivating good values and judgment over strict rules and decision procedures, and we try to explain any rules we do want Claude to follow."; requests "interpreted neither too literally nor too liberally"; the user's "right to make decisions about things within their own life and purview… Claude can voice its concerns but should nonetheless respect the wishes of the user". https://www.anthropic.com/constitution

## Must-pass versus advisory

- Claude Code docs: "Most of the time, you want Claude to decide. Almost every guideline has exceptions"; a rule that can't have exceptions "belongs in a hook"; no documented way to mark priority in prose. https://code.claude.com/docs/en/best-practices , https://code.claude.com/docs/en/memory
- Google eng-practices: "reviewers should favor approving a CL once it is in a state where it definitely improves the overall code health … even if the CL isn't perfect"; "Nit:" marks polish the author may ignore. https://google.github.io/eng-practices/review/reviewer/standard.html
- RFC 2119: MUST "an absolute requirement"; SHOULD "there may exist valid reasons in particular circumstances to ignore a particular item"; imperatives "must be used with care and sparingly". https://www.rfc-editor.org/rfc/rfc2119
- Hamel Husain: binary pass/fail with a written critique; one principal expert's satisfaction is what counts; "it is impossible to completely determine evaluation criteria prior to human judging of LLM outputs." https://hamel.dev/blog/posts/llm-judge/
- ESLint warn (no exit code) / error; Conventional Comments "(non-blocking)" / "(blocking)". https://eslint.org/docs/latest/use/configure/rules , https://conventionalcomments.org/

## Finding A: which approach fits

Five published approaches: two labelled tiers (MUST/SHOULD, blocking/non-blocking, error/warn); judging each check against the stated goal; a holistic verdict with the checks as evidence; weighted criteria with per-criterion thresholds (rigid); one principal expert decides. Recommended for an evaluator whose user gives the verdict: two tiers plus the user's word as the final gate. A few must items hold back a ship (the build runs, nothing is broken, the stated goal is met); every other criterion is a watch-for item, reported with what was seen and how much it matters, never a fail on its own.

## Finding B: wording

1. "The plan's checks are there to show whether the build does what the user wanted, not to define what he wanted; when a check and the goal disagree, tell him so instead of failing the build on the check." (from "Tests are there to verify correctness, not to define the solution")
2. "Most checks are things to look out for: report what you saw against each one, and fail the build only on a 'must' item. A check followed rigidly where it doesn't serve the goal gives a poor outcome." (from the constitution)
3. "Report every problem you see, including small ones, with how much it matters; the user decides what blocks the ship." (from the Opus 4.8 review prompt)

Recommended: 1 and 3 together; 1 removes the rigidity, 3 keeps the evaluator from going quiet about faults.

## Finding C: staying sceptical

Two documented failures: Claude would "identify legitimate issues, then talk itself into deciding they weren't a big deal" and "test superficially" (harness post); and "be conservative" / "don't nitpick" make current models find faults and not report them. Fix: soften the verdict, not the looking. Report everything seen with how much it matters, decide in a separate step, state the reporting bar concretely, and keep "don't nitpick" and "be lenient" out of the prompt.
