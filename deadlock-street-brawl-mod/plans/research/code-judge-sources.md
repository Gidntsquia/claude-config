# Sources for the code judge's description (researched 2026-12-12, 11:31 PM ET)

Answers: Which source backs each line of the code judge's Wanted text, which lines were reworded and why, which citations in vibe-code-tells.md do not hold, the final Wanted text.

## Source table for the draft

Draft lines are in `code-judge.md`, "Proposed Judged loop section". Pages were fetched at 11:31 PM ET; the managers' words come from `release-permission.md`.

| # | Draft line | Sources and exact quotes | Mark |
|---|---|---|---|
| 0 | written and understood by a person who reviewed every line | TheLastFriendly (gamebanana.com/polls/5006): "If you are incapable of cleaning up the code that an AI spit out ... it would very easily be detected as vibe coded". Wiki 2175: "the project must still demonstrate meaningful human creative involvement". No manager asks for "reviewed every line". | manager's words, except "every line" |
| 1 | no comment repeats the line below; comments give the reason | Anthropic prompting best practices: "Only add comments where the logic isn't self-evident." Anaconda: "a comment should explain why, like a constraint, a workaround, or the reason behind a number." arXiv 2605.13280: "redundant comments". | Anthropic |
| 2 | nothing for a case that cannot happen or nobody asked for | TheLastFriendly: "unnecessary functions, calls, etc. that lead nowhere". Anthropic: "building in flexibility that wasn't requested". | manager's words |
| 3 | no one-use helper unless its name says something | Anaconda: "If something is only used once, keep it inline"; "Pull it out when a second caller needs it, or when the name explains something the value can't." Anthropic: "Don't create helpers, utilities, or abstractions for one-time operations" (not re-checked word for word). | Anthropic |
| 4 | no two functions do the same job | Anaconda: "Reinventing a helper that already exists"; "fix the one helper instead of keeping two". | style reference only |
| 5 | no failure is hidden | Anaconda: "so the caller can't tell a timeout from an empty result." Google TS guide: "It is very rarely correct to do nothing in response to a caught exception." | style reference only |
| 6 | no null check on a guaranteed value | Anthropic: "Don't add error handling, fallbacks, or validation for scenarios that can't happen ... Only validate at system boundaries" (not re-checked word for word). Google TS guide: "Repeating the same defenses against a problem that will not exist". Against: CodeRabbit: "AI-generated code often omits null checks, early returns, guardrails". | Anthropic |
| 7 | names say what a thing is today; no version, rule set or plan step | Mekura: "header still says v1.0 at 3.5". CodeRabbit: "nearly 2× more naming inconsistencies." "Rule set or plan step" is our extension. | manager's words (version part) |
| 8 | a number has a name and one line of why | Anaconda: "the reason behind a number". "Has a name" has no source and contradicts line 3's source. | partly, style reference only |
| 9 | code reads in order | Anaconda: "order each file as imports, constants, functions, then classes" (written for Python). | style reference only, weak |
| 10 | major = a reviewer would point to it; quote file and line | Mekura: "the code on the other hand looks ai assisted (debug scaffolding left in the release ...)". TheLastFriendly: "very easily be detected as vibe coded". | manager's words |

## What changed and why

- Line 0: "reviewed every line" becomes the managers' own terms.
- Line 3: worded as Anaconda puts it.
- Line 6: boundary checks stay (Anthropic's "Only validate at system boundaries"; answers the CodeRabbit finding).
- Line 7: limited to versions and numbers today's code does not use.
- Line 8: "has a name" removed.
- New line: debug scaffolding, the tell Mekura cited, with the `SBH` report lines excepted.
- Line 10: a guideline that would make the code harder to follow is not a fault (Fowler: "smells don't always indicate a problem. Some long methods are just fine."; Claude Code best practices: "If you fix every finding, you end up with extra abstraction layers").

## Final Wanted text

    Source code that a GameBanana manager would read as AI-assisted code a person cleaned up, not vibe code. In every file:
    comments give the reason (a constraint, a workaround, where a number comes from), and no comment repeats what the code below it says;
    no function, call, branch, parameter, switch or option leads nowhere: each serves a case this mod meets or a feature that was asked for;
    a helper, wrapper or constant used in one place stays inline unless its name explains something the inline code cannot;
    no two functions do the same job, and no helper redoes what another one already does;
    no failure is hidden: a caught error is not turned into a default, an empty result or silence when the caller needs to tell it apart;
    no null check or fallback guards a value the types or the code just above already guarantee; checks on what the game, Panorama or a log hands in stay;
    no debug scaffolding is left: guessed names, probe lists or logging from trial runs (the SBH log lines the report reads are not scaffolding);
    names say what a thing is in today's code and match across files; no name, header or comment carries a version, rule-set number or plan step that today's code does not use;
    a number's comment gives its reason in one line, not a history of tuning;
    each file reads in order, with related code together.
    A fault is major when a reviewer reading the file would point to it as a sign of AI output nobody cleaned up, as the section's managers did with leftover scaffolding and a stale version header. Following a line where it would make the code harder to follow is not a fault. Name the file and the line numbers and quote the line.

## Corrections to vibe-code-tells.md

- arXiv 2605.13280 supports "redundant comments" and "excessive complexity"; "deep nesting and long parameter lists" (tell 15) is not in its abstract.
- arXiv 2510.10493 (95.8% for 5 models, 88.5% for 20, after comment removal) tells apart which of 20 LLMs wrote code. It does not tell AI-written from human-written code.
- arXiv 2607.05904's 0.72 to 0.94 figure holds word for word; its setting is GSM8K maths, not code.
- Anthropic's "Overeagerness" text credits the tendency to "Claude Opus 4.5 and Claude Opus 4.6".
- The Google TS guide's "about 40 lines" holds, with "think about whether it can be broken up without harming the structure of the program". Its comments section was not read.
- CodeRabbit's "nearly 2×" holds; the numbered-names example is this repo's.
- Not fetched: Ousterhout, typescript-eslint, GitClear, Hamel, Willison, Schluntz, promptaa, Ghostty.
