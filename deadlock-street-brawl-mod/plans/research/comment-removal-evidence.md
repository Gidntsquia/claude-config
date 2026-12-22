# Does removing code comments give better results for coding agents

Answers: does removing all code comments help coding agents or LLMs, who says so, what Anthropic says about comments, which studies measured it, which comments to keep, what a blanket strip breaks, how to stop agents adding comments back.

Researched 2026-12-14, done 8:38 PM ET. "Opened" means the page was fetched; arXiv and NeurIPS pages gave the abstract only, except arXiv 2512.16790 (HTML read in part).

## Who said it

- Unverified: no named researcher (Anthropic, OpenAI, DeepMind, Cursor, Cognition, METR, academic) was found saying that removing comments gives better results for coding agents. Searches: `researcher remove code comments better results coding agents LLM`; `"no comments" coding agents claim researcher tweet 2026 "remove all comments" agent performance Karpathy OR Anthropic OR OpenAI`; a Boris Cherny / Latent Space podcast search.
- Nearest written claim: one anonymous Hacker News comment (https://news.ycombinator.com/item?id=43929768, search snippet only, fetch timed out) saying "Don't add any code comments anywhere" in a system prompt works with strong models.
- Likely origin of "I heard a researcher say": Anthropic's 2026-07-24 post below, or the RepoQA line of arXiv 2512.16790. Neither says comment-free code is better in general.

## Anthropic's guidance

- Thariq Shihipar (Anthropic), "The new rules of context engineering for Claude 5 generation models", 2026-07-24, https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/ (opened).
  - Old Claude Code system prompt: "In code: default to writing no comments. Never write multi-paragraph docstrings or multi-line comment blocks — one short line max."
  - Verdict on that rule: "for a certain subset of prompts, this guidance would be wrong ... specific parts of very complex code might need multi-line comment blocks." And: "without these guardrails for older models, the comments Claude wrote would be incorrect in many cases ... newer models have better judgement and can handle these decisions well without explicit rules."
  - New system prompt: "Write code that reads like the surrounding code: match its comment density, naming, and idiom."
  - The post names "DO NOT add comments" as an example of an instruction that conflicted with others in internal transcripts.
- Prompting best practices (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices, fetched 2026-12-12 by earlier research): "Only add comments where the logic isn't self-evident".
- Claude Code docs (fetched 2026-12-14 by earlier research): CLAUDE.md "works best when it only holds what Claude couldn't work out from the code itself" (https://code.claude.com/docs/en/best-practices); `/doctor` keeps "pitfalls, rationale, and conventions" (https://code.claude.com/docs/en/memory); rules with no exceptions belong in hooks or lint, not CLAUDE.md.

## Measurements

| Source | Result | Direction |
|---|---|---|
| Vitale et al., arXiv 2601.23059, 2026-01-30, ICPC 2026 | Comments "improve ABF accuracy by up to threefold when present in both phases"; "comments detailing method implementation are particularly effective" | comments help |
| Imani et al., "Inside Out", arXiv 2512.16790, 2025-12-18 | RepoQA: "for most LLMs, removing comments improved performance" (Gemini the exception, no numbers). Turning off comment concepts: translation +4.55% to +66.67%, completion down to -15%, refinement BLEU -19.92% to -88.56%. Authors recommend keeping "a variety of comment types" | mixed |
| Eicher and Irgolič, NeurIPS 2026 FAST workshop poster, 2026-12-12, https://neurips.cc/virtual/2026/176319 | SWE-bench Verified: "across two models, removal helps one and harms another" (models and sizes not given). Injected adversarial comments cut task completion by up to about 28% | mixed |
| Pan et al., arXiv 2609.09242, 2026-09-08, Findings of EMNLP 2026 | LiveCodeBench: correct solution comments raise pass@1 by 17.2%; comments for a different problem lower it by 20.8%; comment frequency does not predict pass@1 | correct help, wrong hurt |
| Trivedi and Schmitt (SonarSource), arXiv 2605.20049, 2026-05-19 | 660 Claude Code trials: cleaner code "does not change the agent's pass rate"; 7 to 8% fewer tokens, 34% fewer file revisits. Comments not named as a variable | neutral |

Search snippets only, not opened: arXiv 2409.10781 (changes where code and comment disagree are about 1.5 times more likely to introduce a bug); arXiv 2406.14836 (about one fifth of GPT-4-written comments misdescribe the code); arXiv 2504.04372 (abstract gives a 78% fault-localization loss for meaning-preserving edits, says nothing on comments).

## What the evidence backs

No opened source backs "remove all comments gives better results for agent coding in general". The evidence backs the narrower claim: remove wrong, stale and redundant comments, keep correct comments that carry a reason or describe non-obvious code. The harm measured is from wrong comments and the gain from correct ones, not from absence as such.

## Which comments an agent needs, and where the facts go otherwise

- What helps: "comments detailing method implementation" (2601.23059); comments that "provide correct solution content that prompting cannot reliably elicit" (2609.09242); complex code "might need multi-line comment blocks" (Anthropic).
- Where facts go when comments are removed: CLAUDE.md / AGENTS.md for "what Claude couldn't work out from the code itself", including "pitfalls, rationale". arXiv 2608.20195 (Gao and Chen, 2026-08-20): instruction files and working notes are 60.5% of agents' documentation reads, but code changes before docs do, so facts kept apart from code go stale.
- In this repo the crash rule ("never call `SetFocus`") is in AGENTS.md and enforced by the build. Unit and reason comments have no source-backed home other than the line or a name.

## Downsides of a blanket strip, and keeping comments out afterwards

- Lost constraints: the implementation and reason comments that measurably help go too (inference from the measurements).
- Tool directives are comments (`@ts-expect-error`, `oxlint-disable`, `@ts-check`); a blanket strip deletes them.
- Agents write comments again, or delete ones they do not understand (Hacker News comment, 2026-01, snippet only). Anthropic's blunt "DO NOT add comments" clashed with other instructions.
- Keeping them out: Anthropic's new prompt says "match its comment density", so a repo with no comments steers the model by itself; no-exception rules go in hooks or lint. No core ESLint or oxlint rule bans all comments (`no-inline-comments`, `line-comment-position`, `no-warning-comments` only), so a ban needs a script count.
