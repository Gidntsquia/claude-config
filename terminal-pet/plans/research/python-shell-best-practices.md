# Python and shell best practices measured against scripts/ (2026-12-15)
Answers: what PEP 8, PEP 257, Google's Python and shell guides and the Python docs ask of scripts, how terminal-pet's scripts/ measures against them, where capy_parts.py and capy_panel.py split, what to do with docstrings when comments go.

Researched 2026-12-15 2:01-2:04 AM ET (web pages, an ast walk over `scripts/`).

## Sources
- PEP 8: imports after the module docstring and before constants; constants in capitals; functions lowercase_with_underscores; never `l`, `O`, `I` as names; lines 79 (a team may agree 99); "Comments that contradict the code are worse than no comments"; "Use inline comments sparingly". https://peps.python.org/pep-0008/
- PEP 257: a docstring is "a string literal that occurs as the first statement in a module, function, class, or method", kept as `__doc__`; a script's docstring should be usable as its usage message. It never calls docstrings comments. https://peps.python.org/pep-0257/
- Google Python guide: 3.18 look at a function over "about 40 lines" for a split; 3.17 logic in `main()` behind `if __name__ == '__main__'`; 2.5.4 "Avoid mutable global state"; 3.8.2 "Files should start with a docstring"; 3.16.1 "Avoid abbreviation", single letters only for counters. https://google.github.io/styleguide/pyguide.html
- argparse "automatically generates help and usage messages"; `add_subparsers()` for sub-commands. https://docs.python.org/3/library/argparse.html
- pathlib: "Path is most likely what you need". subprocess: "The recommended approach ... is to use the run() function", `check=True` raises on failure.
- PEP 484: "no desire to ever make type hints mandatory, even by convention".
- Google shell guide: shell for "small utilities or simple wrapper scripts"; over 100 lines, rewrite; "Always quote strings containing variables"; `[[ ]]`, `$( )`; ShellCheck recommended. https://google.github.io/styleguide/shellguide.html

## Measured
- Whole folder: 0 of 300 functions annotated; no `global`; no argparse; no pathlib; every file reads `sys.argv` by hand. 7 of the 10 longest functions are in the uncalled scripts.
- `capy_parts.py`: 2,929 lines, 110 functions, 11 over 40 lines, `emit` 175, `planted` 97; 172 constants; `sys.argv[1] ==` chain ending in `print(__doc__)` (:2925); 42 single-letter names; numbered names `HEAD_028`, `NOSE_028`, `PIVOT_028`, `_LIE3`, `_SIT3`, `L2`; 317 lines mention "round N".
- `capy_panel.py`: 1,164 lines, 63 functions, 4 over 40; a hand-written chain over 9 modes (:1131-1160); round-named `R12`, `R13`, `p028`, venv path `plans/r8` (:61); 37 plan tags like "R5:" in docstrings; 81 `os.path` uses; 17 `open(` outside a `with`; 13 subprocess calls.
- Small live scripts: `capy_frames.py` unused `import os`; `capy_record.py` an `except` that only passes (:85); `capy_r13_report.py` `main` 68 lines; `capy_r13_report.py` and `capy_r9cut.py` carry a round in the file name; `capy_refsheet.py` works at import (:17-21).
- Shell: `check.sh` no `set`; `capy_demo.sh` `set -e`; `capy_panel.sh` `set -euo pipefail`, header still says round 12. With the two uncalled shell scripts gone, each is under 20 lines.
- No linter or formatter is installed (ruff, black, flake8, pyflakes, mypy, pylint, shellcheck, shfmt all missing); venv is Python 3.12.14. `compileall -W error` is clean.

## Where capy_parts.py splits
Sections reference each other with cycles: barrel<->drawing (`light_of`), legs<->poses (`side`, `stand`), drawing->legs (`spine`, `to_world`, `NECK_SLOPE_TO`). Move `side`, `stand`, `light_of`, `spine`, `to_world` into a base module first; then this order has no cycle: base geometry and constants -> head -> barrel -> legs -> drawing -> legs posed -> poses -> colours -> render -> emit -> `__main__`. Unverified: whether the back-references sit only inside function bodies.

## What capy_panel.py reads from the other files
It does not import `capy_parts.py`. `PARAM_FILES` (:117) lists `scripts/capy_parts.py`, `src/capybara.rs`, `src/capybara_art.rs`; `consts_of` (:755-778) keeps only top-level single-name upper-case assignments. Moving a constant to a new file hides it unless `PARAM_FILES` lists that file; annotating it (`X: float = 1`) or a tuple assignment hides it too. `SOURCES` (:118-121) names `capy_frames.py` and `capy_refsheet.py` by path, so a rename must update it.

## Where capy_panel.py splits
By its own banners: constants and tables :60-176; frames and pictures :177-297; replies :298-558; scoring :559-653; reporting :654-736; the parameter table :737-901; the loop :902-1130; `main` :1131.

## Practices in order of visibility
1. No round, plan or version in names (file names, `R12`/`R13`, "R5:" tags, `HEAD_028`, `_LIE3`).
2. Delete the 7 uncalled scripts (2,846 lines).
3. Split the big files and functions.
4. argparse sub-commands in place of the `sys.argv` chains; drop the `measure` stub.
5. Descriptive names for the 42 single letters (keep `x`, `y`, `i`).
6. Module order; no work at import.
7. `with open(...)` everywhere; pathlib is a style choice.
8. `subprocess.run(check=True)` where a failure should stop the run.
9. No swallowed errors (`capy_record.py:85`).
10. Remove the unused import.
11. Shell: quote variables, `set -euo pipefail`, fix the round-12 header.
12. Type hints: optional; annotating constants breaks `consts_of`.
Items 1-6 and 10 can each be counted by an ast or regex check with no new dependency.

## Docstrings once comments are gone
A tokenize comment check does not see docstrings. Five scripts print theirs as usage. Three forms: (a) keep all, though 194 docstring lines in `capy_parts.py` and the "R5:" ones carry the same history the comments did; (b) keep only module docstrings printed as usage; (c) remove function docstrings, move usage into argparse `description`/`help=`, keep one line of module docstring per script. Recommended: (c).
