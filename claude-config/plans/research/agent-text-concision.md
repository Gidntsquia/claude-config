# Making reworded agent text less wordy: earlier practices, approaches, the phone file

Answers: what earlier research and Anthropic say about the length of agent text; which approaches cut wordy agent text and what each saves; why an old-over-new phone file reads as wordy.

Researcher pass of 2026-12-14, 1:29 PM ET, before round 1.

## What earlier research says on length

- `~/files/run-agent-skill-improver/plans/research/start-wording.md`, "Anthropic pages re-checked" and "Why this form": Anthropic sets no length for a subagent prompt or a sentence. Quoted: "Only add context Claude doesn't already have" and "Does this paragraph justify its token cost?" (agent-skills/best-practices, "Concise is key"); "The more specific and concise your instructions, the more consistently Claude follows them" (code.claude.com/docs/en/memory); "Claude already knows most of what you might be tempted to write down" (code.claude.com/docs/en/best-practices). The worker's Start block went from 88 to 51 words on that basis.
- Same file, "Why this form", "No reason clause on any step": rule 4 asks for a reason only "where it adds information; here it adds none". Wording D (with a because clause, about 62 words) was shown to the user and rejected. This is the one recorded case of reasons making agent text too long.
- `~/files/worker-building/plans/research/agent-definition-practices.md`, "Practices" and "Form of a fix": "every line in it takes a little of Claude's attention on every task"; a fix rewrites the existing sentence so "the file does not grow".
- `~/files/rag-investigation/plans/research/prompt-refinement.md`, "Paragraphs and sentences over 80 words" and "Fixed numbers": over 80 words becomes a list; a hard limit such as "one instruction per sentence, in 20 words or fewer" can make prose choppy.
- `~/files/rag-investigation/plans/research/agent-definition-practices.md`, "Practices the 20 rules miss": avoid hard style limits; "Prefer pointers to copies"; no length rule for agent text.
- `~/files/assistant-agent/plans/research/E-concision.md` and `F-word-audit-2026-11-06.md`: about replies, not agent text (each fact once; half-target for reply words).
- `docs/agent-style.md`: rules 4, 8, 20, 41 (see `trial-text-word-counts.md`, "Rules on length"); no cap on a file or a rule.

Measured targets found: 88 to 51 words (0.58) in start-wording; 80 words per paragraph or sentence as a flag line; because-clause of 15 words or less (for replies); CLAUDE.md under 200 lines, SKILL.md under 500 lines. None gives words per rule or per agent file.

## Practices

1. A reason only where it is new to the model (start-wording "Why this form"; agent-style rules 4 and 20).
2. A reason is one clause (rule 4).
3. Cut every clause that does not change what the agent does: parentheticals, "by default" asides, restated formats.
4. Each fact once, where it applies (rule 8).
5. Rewrite the existing sentence instead of adding one (worker-building "Form of a fix").
6. A negative stays only when its positive would lose the limit (rule 1).
7. A numbered list only for ordered steps (rule 2).
8. A word count is a default, not a hard cap (rule 41).
9. Point to text instead of copying it (rule 29).

Researcher's core: 1, 3 and 4, because they come with a precedent the user accepted.

## Approaches

Against the "New" text (19 because clauses of 15–20 words, 300–350 words in all):

1. One reason per group of rules: rule 4 allows it, but it pulls the reason from its rule. Saves about 200 words.
2. Reasons only where the reader would otherwise act wrongly (rule 20, start-wording precedent), with action-free clauses cut. Saves 350–450 words. Keeps "'Not this' alone gives a judge nothing to look for"; drops "because AskUserQuestion takes at most 4", "because each uses what the one before it settled", the pilot-folder reason.
3. Back to the 2026-12-13 text, fixing only the rule-breaking phrases ("Never write, edit or delete", the bare "4 pictures a round", "Judge the work itself"). Saves about 450 words; loses the skip rule, the "Not this" follow-up, the pilot folder as a default and how n is counted unless added back.
4. Move detail to `SKILL.md` or the script and leave a pointer (rules 8, 29). Only 80–150 words can move, because the planner passages are mostly questions only the planner can ask. The script's copy of the prompts' section repeats `judge.txt` and `filter.txt`, which rule 8 argues against.

Researcher's recommendation: 3 as the base, the new behaviours added back in one sentence each, with only the reasons 2 keeps.

## The phone file

The text is the main cause (it roughly doubled in any layout). The layout adds about 830 words: all the old text, and two unchanged sentences (42 words) shown 7 times, about 15 % of the file's 1,939 words; at about 120 words a picture that is 16 pictures. A word-count line per passage plus changed sentences only would be 6–8 pictures now and about 5 after a rewrite; an inline word-diff reads poorly at phone width.
