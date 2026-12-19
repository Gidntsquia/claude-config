# Faults agents leave in code, and the auditor's checklist

Contents: the checklist by letter (an auditor works from it) · what an audit reply holds · limits of an audit · the 15 faults with
their evidence · what stays · ways to clean up, and the one this skill uses

## The checklist, by letter

- **A. Comments and docstrings.** Says what the code already says; tells history, a measurement or a task ("0.1 s faster", "was X
  before", run and issue numbers) that belongs in git; a wall of prose at the top of a file; a docstring that repeats the name; a lint
  suppression with no reason. Name also the comments that hold a reason the code cannot show: those stay.
- **B. Size.** Functions over about 40 lines, files over about 700, nesting over 3 levels, one file that does several jobs. The
  numbers say where to look; the fault is several jobs in one place.
- **C. Density.** Several statements on one line, nested conditional expressions, one-letter names outside a tiny scope, one-liners
  that hold a program, unrelated constants assigned in one tuple.
- **D. Duplication.** The same helper in several files, or the same block twice in one file: name both places. Two functions that
  look alike and would change for different reasons are no duplicate.
- **E. Swallowed errors and needless defence.** A catch that does nothing, `|| true` or `2>/dev/null` where the failure matters, a
  default returned where the caller cannot tell an error from empty; checks for cases that cannot happen; fallbacks no caller
  reaches; support for versions nobody has.
- **F. Dead or speculative code.** Functions, flags, environment overrides and parameters nobody uses, debug scaffolding, trial
  scripts, commented-out code.
- **G. Inefficiency.** A program started in a loop where one start would do, a file read again, work repeated, fixed sleeps or
  polling where an event exists, quadratic scans.
- **H. Wrong tool.** Shell doing parsing that a script language should do, a program inside a heredoc, regular expressions over
  JSON, YAML or HTML, a hand-written copy of a standard-library function.
- **I. Names and layout.** A file name that does not say what is inside (`util`, `helpers`, `data`), two names for one thing, a
  module that does work at import, import-path edits, globals changed by functions, many files sharing a prefix in place of a folder.
- **J. Bugs** seen on the way: wrong behaviour, with the input that shows it.

## What an audit reply holds

The plan made from it is built by someone who decides nothing, so places, names and a concrete target matter more than a summary.

1. Rows, worst first, up to 8 a letter, each `letter | file:line | what is wrong | the fix, concrete | what could change for a user`.
2. Per letter, how many there are in all.
3. Per file over 700 lines, the split: new file names, which functions go in each, how they import each other given how the program
   is started, and what the split does to its start time.
4. What must not change: output lines, exit codes, file formats, environment names and flags that another program, a test or a
   document reads, with who reads them.
5. What is already good and stays as it is.

## Limits of an audit

- Read only: `git status --porcelain` is the same before and after. Counting, searching and linters that write only their own cache
  are fine; tests, installs and the project's own scripts are not run.
- Every caller is searched before something is called dead or is to be renamed: tests, documents, scripts, settings, names built at
  run time, and the sibling projects beside this one, because another project may run it.
- A check ends with its answer. "Grep before deleting" in a reply is the auditor's own work left undone.
- A fault needs a consequence: what breaks, misleads or costs. Taste is no fault, and neither is a place where the project follows
  its own written rule.

## The 15 faults, ranked by evidence

Several measurements:

1. Failure hidden by a broad catch. Let it raise, or catch the one expected error and make the failure visible to the caller;
   narrowing the type alone is no fix. https://arxiv.org/abs/2612.02421 , https://arxiv.org/abs/2603.28592
2. The same logic twice, or a helper reinvented. Keep one, repoint the callers. https://arxiv.org/abs/2601.21276
   (contested: https://arxiv.org/abs/2603.27130 found more duplication in human code)
3. Giant, branch-heavy functions. Split by job, or drive the cases from a table. https://arxiv.org/abs/2603.24755
4. Dead code. Delete it after checking indirect callers: dispatch by name, traps, tests, other scripts. https://arxiv.org/abs/2603.28592
5. Comments that restate the code. Delete them; keep constraints, workarounds and the reason for a number. https://arxiv.org/abs/2605.13280

One measurement, or a vendor's:

6. More than was asked: options, switches, fallbacks. Remove what no caller, document or test uses; a documented option is the
   user's to drop. https://arxiv.org/abs/2612.04613
7. Verbose construction: loops that rebuild a list, names used once. Write the plain idiom. https://arxiv.org/abs/2603.24755
8. Repeated reads and processes. Read once, one process, a builtin. https://www.coderabbit.ai/blog/state-of-ai-vs-human-code-generation-report
9. Repeated string literals. One constant, only where the copies must change together. https://arxiv.org/abs/2601.20109
10. Unchecked commands. Check the result, or say why failure is fine. https://arxiv.org/abs/2606.27733
11. Naming that drifts. One word per idea. https://www.coderabbit.ai/blog/state-of-ai-vs-human-code-generation-report
12. Reaching into another module's private members. Make it public or move the code. https://arxiv.org/abs/2603.28592

Guidance, no measurement:

13. Checks for cases that cannot happen. Delete them inside the program. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
14. One-use helpers, wrappers and constants. Inline them unless the name explains something. https://www.anaconda.com/blog/deslopping-ai-code
15. Leftovers: trial scripts, compatibility shims, commented-out code, history in comments. Delete them; git keeps them.
    https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

How much they matter: over 302,600 agent commits the top Python issues were broad exception handling (14.9%), unused arguments
(8.8%), undefined names (8.6%) and private access (7.1%) (https://arxiv.org/abs/2603.28592). Against 473 human repositories agent
code was 2.3 times as verbose, and a quality prompt lowered the start but not the decay (https://arxiv.org/abs/2603.24755). Told to
clear exception warnings, agents kept the bug in 22.5 to 75% of cases, mostly by narrowing the handler (https://arxiv.org/abs/2612.02421).

Anthropic's words: "Claude Opus 4.5 and Claude Opus 4.6 have a tendency to overengineer by creating extra files, adding unnecessary
abstractions, or building in flexibility that wasn't requested." "Only validate at system boundaries." "Only add comments where the
logic isn't self-evident." (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

## What stays

- Checks on files, arguments, environment, network and other programs' output: agents leave out needed guards as well (fault 13
  against https://www.coderabbit.ai/blog/state-of-ai-vs-human-code-generation-report).
- A comment that gives a reason, a limit of the outside world, or where a number comes from. No source asks for no comments at all.
- A broad catch where one failing item must not stop the others, when it writes the error where someone sees it.
- A long function that reads straight through. "Some long methods are just fine." https://martinfowler.com/bliki/CodeSmell.html
- The project's own conventions, where they are consistent. https://google.github.io/eng-practices/review/reviewer/looking-for.html
- What a reviewer asked to find problems lists beyond real faults: he "will always find *something*", and fixing all of it adds
  layers and tests for cases that cannot happen. https://code.claude.com/docs/en/best-practices

## Ways to clean up

| Way | What goes wrong |
|---|---|
| "Clean this up" | under 8% of the result matches what people chose (https://arxiv.org/abs/2603.04177) |
| `/simplify`, which applies fixes as it finds them | no record, no proof, may add helpers (https://code.claude.com/docs/en/commands) |
| Fewer lines as the goal | reasons are trimmed to move the number |
| Rewrite from a spec | the highest risk of changed behaviour |
| **A list of findings first, then small commits by kind of fault with the proof after each** | slower; this skill's way |

With detailed instructions a model's refactorings still passed the tests only 76% of the time (https://arxiv.org/abs/2603.04177):
the proof in proof.md is part of every change.
