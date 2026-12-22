# The checklist a code auditor works from: ten kinds of fault by letter, and what to write down
Answers: which faults an auditor looks for in existing code, by letter A to J, what an audit reply must hold so a worker can build from it, what an auditor may and may not run.

This is the brief the six auditors of 2026-12-19 worked from, with the repo's own path and commit taken out. The fault letters in every code-audit-*.md file are these.

## Faults, by letter

- **A. Comments and docstrings.** Says what the code already says; tells history, a measurement or a task ("0.1 s faster", "was X before", run and issue numbers) that belongs in git; a wall of prose at the top of a file; a docstring that repeats the name; a lint suppression with no reason. Say also which comments hold a reason the code cannot show: those stay.
- **B. Size.** Functions over 40 lines, files over 700 lines, nesting over 3 levels, one file that does several jobs.
- **C. Density.** Several statements on one line, nested conditional expressions, one-letter names outside a tiny scope, one-liners that hold a program, unrelated constants assigned in one tuple.
- **D. Duplication.** The same helper in several files, or the same block twice in one file: name both places.
- **E. Swallowed errors and needless defence.** A catch that does nothing, `|| true` or `2>/dev/null` where the failure matters; checks for cases that cannot happen; fallbacks no caller reaches; support for versions nobody has.
- **F. Dead or speculative code.** Functions, flags, environment overrides, parameters nobody uses. Search every caller before calling something dead: tests, documents, scripts, settings, other projects that use this one.
- **G. Inefficiency.** A program started in a loop where one start would do, a file read again, work repeated, fixed sleeps or polling where an event exists, quadratic scans.
- **H. Wrong tool.** Shell doing parsing that a script language should do, a program inside a heredoc, regular expressions over JSON, YAML or HTML, a hand-written copy of a standard-library function.
- **I. Names and layout.** A file name that does not say what is inside, two names for one thing, a module that does work at import, import-path edits, globals changed by functions.
- **J. Bugs** seen on the way: wrong behaviour, with the input that shows it.

## What an audit of one part holds

The plan made from the reply is built by a worker who decides nothing, so places, names and a concrete target matter more than a summary.

1. Per letter: how many, and the worst ones as `file:line` with a few words each (up to 8 a letter).
2. Per file over 700 lines: the split. New file names, which functions go in each, how they import each other given how the program is started, and what the split does to its start time.
3. What must not change: output lines, exit codes, file formats, environment names and flags that another program, a test or an agent file reads, with who reads them.
4. What is already good and should be left alone.

## Limits

Read only: `git status --porcelain` is the same before and after. No test run, no install, none of the repo's own scripts. Counting, searching and linters that write only their own cache are fine. Files the user keeps to himself are neither read nor audited.

## What to do better next time

- The six audits ran beside the search for outside callers, so two of them listed as dead what another project runs (`jobs.py pending`; `fails` and `out_lines` of check.py). Give the auditors the list of outside callers, or have each search the sibling projects for its own part.
- One audit wrote "check with a grep before deleting" in place of doing the grep: an open check is the auditor's, not the worker's.
