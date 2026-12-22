# How short the trial patch's agent text should be, with the evidence

Answers: what Anthropic and measured studies say about prompt length and reasons in instructions; which length approach fits the trial patch's agent text; which reasons stay; whether to set a word target.

Researcher pass of 2026-12-14, 1:37 PM ET, after round 1, on the user's answer "Justify an approach with research and get back to me".

## What Anthropic says on length

No word limit for a prompt, skill body, subagent prompt or rule; length costs adherence.

- https://code.claude.com/docs/en/memory: "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence"; "The more specific and concise your instructions, the more consistently Claude follows them".
- https://code.claude.com/docs/en/best-practices: "every line in it takes a little of Claude's attention on *every* task"; "If the line is getting lost in a long file, the file needs to be shorter."
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices: "Only add context Claude doesn't already have"; "Does this paragraph justify its token cost?"; "Write minimal instructions: Create just enough content to address the gaps and pass evaluations"; "Does the Skill avoid over-explaining?"; SKILL.md "under 500 lines".
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents: "the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome"; "minimal does not necessarily mean short".

## What Anthropic says on reasons

- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices: "Providing context or motivation behind your instructions, such as explaining to Claude why such behavior is important, can give Claude more information about your goals"; "Claude can generalize from the explanation". Its example reason is one clause.
- No source says outright when a reason can be left out. Nearest, skills page: "Does Claude really need this explanation?" and "Remove the explanation about what win rate means - Claude already knows that." The same page asks for "No 'voodoo constants' (all values justified)".

## Measured evidence

- IFScale (arXiv 2507.11538): claude-opus-4 followed 100 / 100 / 94.6 / 67.9 / 44.6 % of 10 / 50 / 100 / 250 / 500 instructions; claude-sonnet-4 100 / 98.0 / 94.4 / 77.2 / 42.9; earlier instructions are favoured.
- Harada et al. (arXiv 2509.21051): "performance consistently degrades as the number of instructions increases".
- At 25 to 41 rules this text sits where measured loss is near zero, so the measurements do not decide its length; Anthropic's guidance and the user's reading do.

## House level

`agents/planner.md` at HEAD `4369d7c`: the `## Judged loop` bullet has 308 words in 10 sentences, 3 with "because" (30 %); all plan-format bullets 893 words, 35 sentences, 10 "because" (29 %). The trial text on 2026-12-13: 25 sentences, 3 "because" (12 %). The reworded text: 41 sentences, 19 "because" (46 %); its four planner passages 61 %. Counts are ±1 sentence.

## Approaches

- (a) Old wording with small fixes, about 750 words (passages 1–11: 496 to about 621, +25 %; passage 12 is the script's copy and no agent reads it as extra text). Keeps every added behaviour and pinned string; follows the 88-to-51-word precedent the user accepted. Loses nothing.
- (b) Cut only explaining clauses, about 800. Keeps the longer sentences (26.8 against 22.2 words), sub-bullets, restated defaults and asides: it removes reasons but not the wordiness.
- (c) At most 555. A fixed cap breaks agent-style rule 41; passages 1–11 would need about 496 words, 125 under the drafts, which drops the "Not this" follow-up, the skip rule or passage 11's line.
- (d) Half of now, about 550. Matches no source and ties the length to the overlong text.

Recommended: (a), with (b)'s cutting rule inside passages 1 and 3. It would be the wrong pick if the user still calls about 620 words wordy (then (c)), or if a planner run writes `Rejected: <path> | Not this` or puts a loop section in a pilot plan (then the cut went too far).

## What goes and which reasons stay

Cuts, by passage (drafts: `trial-text-word-counts.md`, "Drafts"):

1. Pilot: the pilot-folder reason becomes "(outside the script's `plans/loop/`)"; "name another folder when…" becomes "by default"; the skip rule's reason goes; "the section and the time-limit question come with the replan" merges into the first sentence.
2. Carrying: "because each uses what the one before it settled" and "and `check` passes only when each judge fails what the user rejected" go.
3. Labelling: "whatever kind of file it is", the steer-toward/away reason, "these three labels are defaults, reworded…" (becomes "offer the default labels"), the reasons on "Every path keeps its place", "4 a round" and "Unsure", and the `<example>` go. The "4 a round" sentence can go whole: the tool refuses a fifth question.
4. Form of the lines: the script reason goes.
5. SKILL anchors: "n being the line's place among those lines" comes back; "and the next `check` copies it again" goes.
6. Changed line: the 2026-12-13 text.
7. Status: "the count of the user's anchors, which it prints as" goes.
8. First turn: the "only repeats it" reason goes; the script's condition "and not also listed under `References:`" is added.
9, 10. Examples sections: the pinned reasons shorten to "because the examples are not the work being judged" / "…checked".
11. What counts: "because the owner has already said it is not wanted" goes.

Five reasons stay, each for the wrong act it prevents:

1. Pilot, "`check` holds the judges to what the user rejected or accepted, and nothing is judged yet": else the planner writes the loop section before any verdict exists.
2. "copied, because every judge reads them": else the planner paraphrases the user's words.
3. "'Not this' alone gives a judge nothing to look for": else a rejection names no fault.
4. "they are the user's judgement": else the worker edits anchors to make `check` pass.
5. "the examples are not the work being judged" (pinned by the tests): else judges score the reference.

That is about 6 "because" in about 25 sentences (24 %), near the house 29 %.

## Target

No source gives a sound word number. The plan gives the cutting rule and reports the count afterwards, with one default ceiling: about 620 words for passages 1–11 (1.25 × 496: the 2026-12-13 text plus about 125 words for the four added behaviours: skip rule, "Not this" follow-up, passage 11's line, passage 8's condition). Passage 12 is counted apart. No ratio to the reworded text.
