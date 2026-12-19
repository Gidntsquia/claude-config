# Python: practices, tools, proof

The project's own rules and its oldest supported Python come first (`requires-python`, the CI matrix).

## Rules

1. One statement a line. https://google.github.io/styleguide/pyguide.html
2. A function does one thing; over about 40 lines, look for a seam ("no hard limit"). Same page, 3.18
3. Comments say why; a stale one is corrected or deleted. https://google.github.io/eng-practices/review/reviewer/looking-for.html
4. Only what is needed now; generic code for a guessed future goes. Same page
5. Specific exceptions around the smallest `try`; a broad catch records the error. https://peps.python.org/pep-0008/
6. No mutable module state unless the reason stands beside it. https://google.github.io/styleguide/pyguide.html (2.5)
7. `subprocess.run()` states `check=` each time; `check=False` where the code is read. https://docs.python.org/3/library/subprocess.html
8. Files open in a `with`, and text files name their encoding. https://docs.python.org/3/library/functions.html#open
9. A script's work is in `main()`, with nothing done at import. https://docs.python.org/3/library/__main__.html
10. A script's docstring is its usage text. https://peps.python.org/pep-0257/
11. Errors go to stderr with a non-zero exit code. https://clig.dev/
12. A formatter settles layout. https://docs.astral.sh/ruff/formatter/

Not mechanically: 79 columns in code written to 120; imports at the top where a rare one is delayed for start time; a docstring on
every function; `check=True` everywhere; narrowing each broad catch (some keep one failing item from stopping the rest); magic
numbers, exception wording and complexity counts (a place to look, no fault in themselves).

## Splitting a big script

A thin script at the old path plus sibling modules keeps its command and starts faster, because Python compiles a directly run file
again at each start and keeps only imported ones compiled (measured on a 2,726-line script: 130-142 ms as one file, 54-63 ms split).
https://docs.python.org/3/tutorial/modules.html

- It works through a symbolic link: Python puts the script's real folder on `sys.path`.
- A sibling is never named after a standard-library module.
- An installer that copies files one by one needs the new files on its list.

## Tools

Run through `uvx`, with no install; keep the version pinned once it is in the project's checks.

| Command | Finds |
|---|---|
| `uvx ruff check --select F,E7,E9,B,BLE,S110,S112,SIM,C4,PIE,PLW,UP,ARG,RUF100 .` | hidden errors (BLE001, S110), unused (F401, F841, ARG001), several statements a line (E701, E702), unchecked runs (PLW1510), verbose forms |
| `uvx ruff check --select C901,PLR0912,PLR0915 .` | where the big functions are |
| `uvx ruff check --select ERA001,SLF001 .` | commented-out code, private access |
| `uvx vulture --min-confidence 60 .` | unused functions and attributes; check names built at run time |
| `uvx pylint --disable=all --enable=duplicate-code --min-similarity-lines=6 <folder>` | duplicates |
| `uvx ruff format --diff .` | layout |

https://docs.astral.sh/ruff/rules/ . Only ruff's safe fixes: an unsafe one can change behaviour or drop a comment.
https://docs.astral.sh/ruff/linter/#fix-safety

Not below Python 3.10: `match`, `X | Y` at run time, `zip(strict=)`, `dataclass(slots=True)`. https://docs.python.org/3/whatsnew/3.10.html

## Proof

Comments and layout: `ast.dump(ast.parse(source))` is equal before and after, with docstrings taken out when they changed. A split:
the set of `ast.dump` of every function is equal except for those the commit names. https://docs.python.org/3/library/ast.html

## Only a reader finds

`except ValueError: return None` where the caller takes `None` for "nothing there"; a check of an argument its only caller has
checked; a helper that renames a library call; a comment that tells what the code was before.
