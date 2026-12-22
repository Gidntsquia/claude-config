# Online evidence on reasons and length in agent instructions

Answers: what Anthropic, OpenAI, Google, Cursor, HumanLayer, Hamel Husain and published studies say and measure about giving reasons in prompts, agent-file length, and judge prompts with examples; whether they back the trial text's middle ground.

Three researcher passes of 2026-12-14, 1:47–1:49 PM ET, after round 3, on the user's answer "I want you to back your answer up with online research". Pages were fetched live. WebSearch and WebFetch stopped part-way with "You've hit your 5-hour limit · resets 5pm (America/New_York)"; two researchers then read known URLs with `curl`, so "no source says X" means none of the pages read says it.

## Anthropic's guidance

- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices: "Providing context or motivation behind your instructions, such as explaining to Claude why such behavior is important, can give Claude more information about your goals and help it deliver more targeted responses."; "Claude can generalize from the explanation."; its example reason is 11 words. Also "Remove over-prompting." and "The fix is to soften any aggressive language."
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices: "Only add context Claude doesn't already have"; "Does Claude really need this explanation?"; "Does this paragraph justify its token cost?"; "Claude Opus (powerful reasoning): Does the Skill avoid over-explaining?"; "Examples convey the desired style and level of detail to Claude more clearly than descriptions alone."
- https://code.claude.com/docs/en/skills: "State what to do rather than narrating how or why."
- https://code.claude.com/docs/en/best-practices: CLAUDE.md "works best when it only holds what Claude couldn't work out from the code itself"; "Either the file has grown long enough that the line gets lost, or the line is a rule that can't have exceptions".
- https://code.claude.com/docs/en/memory: `/doctor` "cuts content Claude can derive from the codebase … and keeps pitfalls, rationale, and conventions that differ from tool defaults."
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents: "the smallest possible set of high-signal tokens"; "minimal does not necessarily mean short".
- skill-creator (https://raw.githubusercontent.com/anthropics/skills/main/skills/skill-creator/SKILL.md): "Try to explain to the model why things are important in lieu of heavy-handed musty MUSTs."

## Anthropic's own prompts, measured

Share of sentences with a reason (a floor: reasons written with "so", a dash or a colon are missed):

| prompt | sentences | "because" | any reason marker |
|---|---|---|---|
| Claude Opus 5.5 system prompt | 634 | 0.5 % | 5.4 % |
| skill-creator SKILL.md | 292 | 1 % | 8 % |
| docx SKILL.md | 44 | 0 | 7 % |
| pdf SKILL.md | 11 | 0 | 0 |
| mcp-builder SKILL.md | 119 | 0 | 0 |
| frontend-design SKILL.md | 77 | 0 | 1 % |

A reason there is one clause of 4 to 12 words. The middle ground's 38 % is about 5 times above this; the comparison is loose, because those prompts are general behaviour rules and this text records repo decisions a reader cannot work out alone. Sources: https://platform.claude.com/docs/en/release-notes/system-prompts/claude-opus-5-5 and github.com/anthropics/skills.

## Other vendors and practitioners

- OpenAI Codex AGENTS.md guide (https://developers.openai.com/codex/guides/agents-md): "Keep rules concise, explain the behavior to flag and any safe path or exception, and reserve formatting and lint checks for CI."
- OpenAI Codex prompting guide: reasons in its own prompt are one clause ("because `rg` is much faster than alternatives like `grep`"); most rules carry none.
- OpenAI GPT-4.1 guide (archived): "a single sentence firmly and unequivocally clarifying your desired behavior is almost always sufficient"; "ensure that any important behavior demonstrated in your examples are also cited in your rules."
- OpenAI reasoning guide: "Keep prompts simple and direct".
- Google Gemini (https://ai.google.dev/gemini-api/docs/prompting-strategies): "Be precise and direct: State your goal clearly and concisely. Avoid unnecessary or overly persuasive language."; "We recommend to always include few-shot examples in your prompts."
- HumanLayer (https://www.humanlayer.dev/blog/writing-a-good-claude-md): "your CLAUDE.md file should contain as few instructions as possible"; frontier models "can follow ~150-200 instructions with reasonable consistency"; "< 300 lines is best".
- Cursor rules (https://cursor.com/docs/context/rules): "Keep rules under 500 lines"; mistakes include "Adding instructions for edge cases that rarely apply" and "Duplicating what's already in your codebase".
- Hamel Husain on judge prompts (https://hamel.dev/blog/posts/llm-judge/): "the critique should be detailed enough so that you can use it in a few-shot prompt for a LLM judge… Being too terse is a common mistake."
- No page gives a share of rules that should carry a reason or a word count per rule.

## Studies

- Do Coding Agents Follow AGENTS.md? (arXiv 2611.04367, 86 tasks, about 1,032 sessions per style): on Claude Code / claude-opus-5 a rule was followed 78.0 % of the time without a reason and 77.2 % with one "because" clause; "adding a reason to a direct instruction made no difference". Measured only on the case the rule names.
- Lampinen et al. (arXiv 2204.02329): explanations of examples "can improve performance"; "only large models benefit".
- Kundu et al. (arXiv 2310.13798): "the largest dialogue models can generalize from this short constitution" (training, not a prompt).
- Du et al. (arXiv 2510.05381): "performance still degrades substantially (13.9%--85%) as input length increases". Shi et al. (arXiv 2302.00093): irrelevant sentences lower accuracy.
- Evaluating AGENTS.md (arXiv 2602.11988): context files do "not generally improve task success rates, while increasing inference cost by over 20% on average". arXiv 2607.27250: context strategy "does not measurably move correctness" (bounds of 10–15 points).
- Judging the Judges (arXiv 2406.12624): prompts of 45 to 301 tokens; "Top performers show high alignment with humans even with minimal instructions, while they slightly improve with more detailed prompts."
- Song et al. (arXiv 2406.11629): a judge given examples with rationales "performs better than" one given examples alone.
- Not found: a study testing, inside a prompt, whether a reason helps with cases the rule does not name; a study comparing a short and a long wording of the same rules file; a study giving a judge a person's written critiques.

## Verdicts

- The rule ("a clause stays when a reader without it would act differently") is supported: Anthropic's `/doctor` wording and "Only add context Claude doesn't already have" match it, and Codex's "explain … any safe path or exception" is the nearest stated rule elsewhere. No source states a sharper test.
- No source backs the 958-word rewording.
- Restating reasons are measured as neutral (78.0 % against 77.2 %), so cutting them costs nothing; reasons for unnamed cases rest on indirect evidence only.
- 621 against 724 against 958 words inside a 4,400-word file is inside the noise of everything measured; the choice rests on guidance and the user's reading.
- Anthropic's own practice leans shorter than the middle ground: 38 % of sentences with a reason against at most 8 %.
- One kept clause fails the middle ground's own rule: "4 a round because AskUserQuestion takes at most 4" (the tool's definition already gives the limit).
- Toss-ups: the `SKILL.md` anchors reason ("because they are the user's judgement") could go under "State what to do rather than narrating how or why" or stay as rationale under `/doctor`; the cut `<example>` of a labelling question has weak backing to return (Anthropic's and Gemini's lines on examples) if it shows the question's wording.
- Judge prompts: both one-clause reasons stay (measured cost nil; rationale evidence slightly positive; Hamel's "too terse" warning).
