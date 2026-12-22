# Vibe-code tells (researched 2026-12-12, about 11:06 PM ET)

Answers: What are the tells of vibe-coded or AI-written source code, what do GameBanana managers check, what does Anthropic say, how do people deslop AI code, which lint rules and style guides apply, does disclosure matter.

## The rule

- R-DL.847, unchanged since 2026-11-20 (`curl https://gamebanana.com/apiv11/Game/20948/Rules`, 11:05 PM ET): "Submissions containing AI-generated content either in the submission page or the submission itself (renders, screenshots, UI changes, textures, models, materials, voice clips, music, requests, vibe code, etc.) are strictly forbidden with the sole exception of AI assisted coding, which requires them to follow the site rules".
- Poll 5006: "vibe coding does not fall under AI assisted coding".
- TheLastFriendly, 2026-06-10: "If you are incapable of cleaning up the code that an AI spit out, with unnecessary functions, calls, etc. that lead nowhere, it would very easily be detected as vibe coded ... We're expecting honesty".
- Mekura, on the withheld mod Liberty: "the code on the other hand looks ai assisted (debug scaffolding left in the release like the 40+ guessed parry class names in liberty_unit.vts, header still says v1.0 at 3.5, zero todos)".
- Reviewers have cited the shipped files (a file inside the release, a stale header) and the repo ("a github repo has Claude as a contributor"). R-DL.872 asks for open source or staff access. For this mod the bundled draft script in the vpk is what a manager opens first, the GitHub source and history second.

## What Anthropic says

- Prompting best practices, "Overeagerness" (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices): the models "have a tendency to overengineer by creating extra files, adding unnecessary abstractions, or building in flexibility that wasn't requested". Its sample prompt: "Only add comments where the logic isn't self-evident"; "Don't add error handling, fallbacks, or validation for scenarios that can't happen ... Only validate at system boundaries"; "Don't create helpers, utilities, or abstractions for one-time operations". Same page: "Tests are there to verify correctness, not to define the solution".
- Claude Code best practices (https://code.claude.com/docs/en/best-practices): rules with no exceptions go in hooks and lint; review in a fresh subagent; "A reviewer that's asked to find problems will always find something. If you fix every finding, you end up with extra abstraction layers and tests for cases that can't happen."
- Erik Schluntz, "Vibe coding in prod" (https://lawwu.github.io/transcripts/fHWFF_pnqDk.html): vibe coding is "forget that the code even exists"; keep it to "leaf nodes"; "there is not a good way to measure or validate tech debt without reading the code yourself".

## The tells

"TS" marks a TypeScript-specific check.

1. A comment restates the line below it. (arxiv.org/abs/2605.13280; anaconda.com/blog/deslopping-ai-code; Google TS guide)
2. Comments say what, not why, on nearly every block; high comment density (this repo: 723 comment lines in 4,724 lines of `src/draft`). (anaconda.com)
3. Comments narrate change history or past versions (this repo: 91 such lines in `src/draft`). (Mekura)
4. A header or version string disagrees with the release. (Mekura)
5. Debug scaffolding left in the release: guessed identifiers, probe lists, log calls in normal play (`main.ts` has 29 `say(` calls). (Mekura)
6. Functions or calls that lead nowhere: unused exports, unreachable branches, results computed and dropped. (TheLastFriendly)
7. TS: try/catch around code that cannot throw, or an empty catch (`main.ts` has 13 `catch`). (anaconda.com; Google TS guide; pro-workflow /deslop)
8. TS: null checks and fallbacks for values the types already guarantee. (Anthropic "Overeagerness")
9. Fallbacks that hide failure: a default returned where the caller cannot tell an error from empty. (anaconda.com)
10. Helpers, constants or wrappers used once. (Anthropic; anaconda.com)
11. Near-duplicate functions, or the same logic in two places. (gitclear.com/the_ai_code_quality_maintainability_gap; anaconda.com)
12. A helper reimplemented next to an existing one. (anaconda.com)
13. Naming that drifts between files; numbered names such as `rules8`, `call058`. (coderabbit.ai state-of-AI-vs-human report)
14. Giant files and functions (`core.ts` 2,106 lines, `main.ts` 1,983). (anaconda.com; Google TS guide "about 40 lines")
15. Deep nesting and long parameter lists. (arxiv 2605.13280)
16. Flexibility nobody asked for: switches, env flags, options for hypothetical futures. (Anthropic)
17. TS: `as` casts, `as any` or `!` used to silence the checker. (/deslop; Google TS guide)
18. TS: redundant type annotations on inferred values. (Google TS guide)
19. TS: lint suppressions with no reason given. (anaconda.com)
20. Tests that restate the implementation or hard-code expected outputs. (Anthropic; anaconda.com)
21. Test volume far beyond the code it covers. (promptaa.com)
22. Magic numbers carrying paragraphs of tuning history in place of a named constant with one line of why. (Mekura; Fowler "Comments" smell)
23. Dead code and leftover temp scripts or probe files in the repo. (Anthropic; TheLastFriendly)
24. Banner, emoji or decorative comments; code too uniform. Weak evidence. (anaconda.com; Mekura "zero todos")
25. Code in the wrong place: imports inside functions, definitions out of order. (anaconda.com)
26. Commits that bundle many unrelated changes. (anaconda.com)
27. Verbose docs and README prose with filler. (Ghostty AI_POLICY)

Caveat: arxiv.org/abs/2510.10493 identifies LLM-written JS from structure with comments removed at 88-96% accuracy. Style edits lower the obvious signals and cannot prove human authorship.

Recommended for the judge: tells 3 to 11, 14 and 17 first; they match the managers' words and each can be checked in a file.

## What the managers check

- "unnecessary functions, calls, etc. that lead nowhere": tells 6, 10, 16, 23.
- "debug scaffolding left in the release": tell 5. "header still says v1.0 at 3.5": tells 3, 4. "zero todos": tell 24.
- Order of weight: (1) shipped bundle free of probes, stale versions and dead paths; (2) no dead or one-use code; (3) a disclosure that matches the code. No manager has named comment style or naming.

## Deslop practices

- Anthropic's anti-overengineering block in AGENTS.md; deterministic checks in lint or CI, not prose.
- "Deslop" passes: remove obvious comments, try/catch on trusted paths and `any` casts; keep real boundary checks. Delete first; turn recurring review findings into lint rules; small commits.
- Do not fix every reviewer finding: that adds layers.
- oxlint 1.97.0 (installed) has: max-lines, max-lines-per-function, max-depth, max-params, max-statements, complexity, no-warning-comments, no-console, no-debugger, no-empty, no-useless-catch, no-else-return, no-lonely-if, no-useless-return, no-nested-ternary, no-magic-numbers, typescript/no-explicit-any, typescript/no-non-null-assertion, typescript/consistent-type-assertions, and type-aware no-unnecessary-condition and no-unnecessary-type-assertion. Today's `.oxlintrc.json` enables only the typescript and oxc plugins and no-unused-vars as warn.
- Unverified: whether the type-aware rules need the extra `oxlint-tsgolint` package.
- knip (unused exports and files) and jscpd (duplicates) can run once through `npx` without becoming dependencies.

## Refactor references

- Google TypeScript Style Guide (https://google.github.io/styleguide/tsguide.html): comments that add information, no trivially inferred types, assertions only with a reason, no empty catch, focused try blocks, functions over about 40 lines deserve a look. Mostly lint-checkable.
- typescript-eslint recommended and strict; Fowler's smells (Duplicated Code, Long Function, Long Parameter List, Speculative Generality, Comments, Mysterious Name); Ousterhout's red flags (Pass-Through Method, Comment Repeats Code, Vague Name, Shallow Module), which need judgement and go to the judge. The last three pages were not fetched this run.

## Disclosure

- Wiki 2175 allows AI to write "individual lines, functions, or entire blocks of code" if a human contributes meaningfully and the tool is named. Live Deadlock mods declaring "substantial" AI use are not withheld.
- Liberty was withheld because its declared level did not match the code; leftover scaffolding was the evidence.
- Hiding authorship is the bigger risk: the repo history and Claude co-author lines are public. Aim at code quality with honest disclosure (Code/Logic as Major, Claude Code named).
- Simon Willison: code an LLM wrote that "you've reviewed, tested, and understood" is "not vibe coding" (https://simonwillison.net/2025/Mar/19/vibe-coding/).
