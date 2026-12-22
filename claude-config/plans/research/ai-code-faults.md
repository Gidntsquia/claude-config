# Faults AI agents leave in code, with evidence, tools and the way to remove them
Answers: which faults AI coding agents leave in Python and Bash scripts ranked by evidence, what each looks like and its fix, which ruff, shellcheck, vulture or jscpd rule finds it, how to remove AI slop from a working code base, what goes wrong, what Anthropic says about over-engineering and comments.

Found 2026-12-19, 12:30-12:32 ET, by a researcher. "Text" = relevant passages of the full paper read; "abstract" = only that. The ranking is the researcher's judgement; Python and Bash forms are his translation, since no study measured Bash.

## The 15 faults, ranked by evidence

Strong (several measurements):

1. **Failure hidden by a broad catch.** `except Exception: return None`; in Bash `2>/dev/null || true` on a command that matters. Fix: let it raise, or catch the one expected error and make the failure visible to the caller; narrowing the type alone is no fix. https://arxiv.org/abs/2612.02421 , https://arxiv.org/abs/2603.28592
2. **Same logic written twice, or a helper reinvented.** Fix: keep one, repoint the callers. Contested: 2603.27130 found more duplication in human code. https://arxiv.org/abs/2601.21276
3. **Giant, branch-heavy functions.** New cases patched into `main()`. Fix: split by job, or drive the cases from a table. https://arxiv.org/abs/2603.24755
4. **Dead code.** Unused arguments, imports, functions, unreachable branches. Fix: delete after checking indirect callers (dispatch by name, traps, tests, other scripts). https://arxiv.org/abs/2603.28592
5. **Comments that restate the code.** Fix: delete; keep constraints, workarounds and the reason for a number. https://arxiv.org/abs/2605.13280

Medium (one measurement, or a vendor's):

6. **More than was asked.** Unrequested options, environment switches, fallbacks. Fix: remove what no caller, document or test uses; ask before removing a documented option. https://arxiv.org/abs/2612.04613
7. **Verbose construction.** Loops that rebuild a list, names used once, repeated empty checks. Fix: the plain idiom. https://arxiv.org/abs/2603.24755
8. **Repeated I/O and processes.** The same file read twice, a process per item, `cat | grep | awk` in a loop. Fix: read once, one process, a builtin. https://www.coderabbit.ai/blog/state-of-ai-vs-human-code-generation-report , https://google.github.io/styleguide/shellguide.html
9. **Repeated string literals.** Fix: one constant, only where the copies must change together. https://arxiv.org/abs/2601.20109
10. **Unchecked commands.** `cd` without `|| exit`, `local x=$(cmd)` masking the status, `subprocess.run` with the result ignored. Fix: check it, or say why failure is fine. https://arxiv.org/abs/2606.27733
11. **Naming that drifts.** One idea under several names. Fix: one word per idea. https://www.coderabbit.ai/blog/state-of-ai-vs-human-code-generation-report
12. **Reaching into private members of another module.** Fix: make it public or move the code. https://arxiv.org/abs/2603.28592

Weak (guidance, no measurement):

13. **Checks for cases that cannot happen.** Fix: delete inside the program; keep checks on files, arguments, environment, network and other programs' output. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
14. **One-use helpers, wrappers, constants.** Fix: inline unless the name explains something. https://www.anaconda.com/blog/deslopping-ai-code
15. **Leftovers.** Trial scripts, compatibility shims, commented-out code, change history in comments. Fix: delete; git keeps it. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5

Faults 1 and 13 pull against each other: CodeRabbit finds AI code also omits needed guards. Work on 1 to 5 first.

## Key numbers

- "Debt Behind the AI Boom" (302.6k AI commits, text): top Python issues are broad exception handling 14.9%, unused argument 8.8%, undefined name 8.6%, private-member access 7.1%, unused import 6.3%; 22.7% of issues survive. https://arxiv.org/abs/2603.28592
- SlopCodeBench (text): against 473 human repos, agent code is 2.3x more verbose with 2.0x more complexity in big functions; a quality prompt lowers the start but not the rate of decay. https://arxiv.org/abs/2603.24755
- "Green CI, Swallowed Errors" (text): told to clear exception warnings, agents kept the bug in 22.5-75% of traps, usually by narrowing the handler; CI plus ruff's exception rules accepted 50% of wrong repairs. https://arxiv.org/abs/2612.02421
- "Don't Over-Engineer It" (abstract): a short minimal-change prompt cut over-engineering by 40%. https://arxiv.org/abs/2612.04613
- "More Code, Less Reuse" (text): agent changes 1.87x human redundancy. https://arxiv.org/abs/2601.21276
- Cleaner code, 660 Claude Code trials (abstract): same pass rate, 7-8% fewer tokens, 34% fewer file revisits. https://arxiv.org/abs/2605.20049
- Counterweights: 2603.27130 (differences "rather small", human code had more duplicated lines) and 2507.00788 (151 developers, no systematic maintainability difference).

## What Anthropic's current pages say

- "Claude Opus 4.5 and Claude Opus 4.6 have a tendency to overengineer by creating extra files, adding unnecessary abstractions, or building in flexibility that wasn't requested." "Don't create helpers, utilities, or abstractions for one-time operations." "Don't add error handling, fallbacks, or validation for scenarios that can't happen. Trust internal code and framework guarantees. Only validate at system boundaries." "Only add comments where the logic isn't self-evident." https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- A reviewer asked to find problems "will always find *something*. If you fix every finding, you end up with extra abstraction layers and tests for cases that can't happen." https://code.claude.com/docs/en/best-practices
- Newest guidance replaces "default to writing no comments" with "match its comment density, naming, and idiom". https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/
- `/simplify [target]` is a bundled skill: four agents check reuse, simplification, efficiency and level of abstraction, then it applies fixes; it does not look for correctness bugs. https://code.claude.com/docs/en/commands

## Which tool finds which fault

Rule codes checked in ruff's rule table (0.17.8); (d) = on by default.

| Fault | Tool and setting | Needs a reader for |
|---|---|---|
| 1 hidden failure | ruff BLE001(d), E722(d), S110(d), S112(d), TRY203(d), B904 | whether the caller must know |
| 2 duplicates | `pylint --disable=all --enable=duplicate-code --min-similarity-lines=6`; `jscpd` 5.4.4 (Python and Bash) | same job in different words |
| 3 big functions | ruff C901, PLR0912, PLR0915, PLR0913 | where to split |
| 4 dead code | ruff F401(d), F841(d), F811(d), RUF059(d), ARG001, ARG002; `vulture --min-confidence 60`; shellcheck SC2034, SC2317, SC2329, SC2120 | traps, names built at run time |
| 5, 15 comments | ruff ERA001 (commented-out code only) | restating and history comments |
| 7 verbose | ruff SIM102(d), SIM103(d), C416, C419(d), PERF401, RET504, RET505, PLR5501; shellcheck SC2005, SC2181 | single-use names |
| 8 inefficiency | shellcheck SC2002 (optional), SC2126, SC2143; ruff PERF402(d) | repeated reads, process starts |
| 10 unchecked | shellcheck SC2155, SC2164, SC2015, SC2086, SC2046; ruff PLW1510(d) | whether failure matters |
| 12 private access | ruff SLF001 | |
| 6, 9, 11, 13, 14 | none worth using | all of it |

Suppressions: RUF100(d), PGH004. PLC0415 (imports inside functions) stays off here: rare modules are imported where used for start time. Only ruff's default safe fixes: unsafe ones can change behaviour or drop comments.

## Ways to remove slop, and the one that fits

| Approach | Backing | What goes wrong |
|---|---|---|
| A. Open request ("clean this up") | none | CodeTaste: under 8% match with what humans chose |
| B. `/simplify <path>` or Anthropic's code-simplifier agent | official | applies fixes without hunting bugs; may add helpers |
| C. Fewer lines as the goal | one practitioner, 31.7% removed, tests green | trimmed comments to move the number |
| **D. Findings list first, then small commits by fault type, tests after each** | CodeTaste, Anaconda, the same practitioner | slower; needs good tests |
| E. Rewrite from a spec | practitioner | highest behaviour risk |

D's order: green `test/run` and baseline counts; findings list by file and line; delete dead code; merge duplicates; fix hidden failures one by one in their own commits, because they change behaviour on purpose; simplify big functions; comments last, by hand; fresh-context review of the diff for changed behaviour, lost reasons and new abstractions, without fixing every finding; put the few rules that recurred into the repo's checks.

Numbers on the risk: with detailed instructions GPT-5.2's refactorings passed the tests 76% of the time (CodeTaste, https://arxiv.org/abs/2603.04177); 91% of Claude Code's Java refactorings were annotation edits (https://arxiv.org/abs/2601.20160); quality prompts do not slow decay, so the guard has to be a check, not prose.

Leave out as mod- or Rust-specific: oxlint, knip, GameBanana rules, golden files, the zero-comments rule, 500/400-line caps, npm folder rules, hiding Co-Authored-By trailers.
