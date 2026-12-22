# Directive: wordstat, a reading-time and word tool for Markdown notes (a trial of builders' directions)

## The user's words

- "I simply want the different builders to go in different directions once they start each phase so that we explore the build space more"
- On a real run as proof: "Yes, require it" (a real unattended run whose builders' versions clearly differ)
- Builders: 3. Caps: $2.50 and 60 turns for each session, 2 rounds for each phase (set by the worker for this trial).

## What to build

`wordstat`, a command-line tool in Python 3 (standard library only, no packages to install) that reads a Markdown
note and says how long it takes to read and which words it leans on; then a page that shows the same. The sample
notes are in `samples/`. How the code is laid out, tested and split into parts is the builder's choice; the one
fixed entry point is `wordstat.py` at the top of the repository.

Definitions the checks use:
- Lines between two fence lines (a line starting with three backticks) are code and are not counted; the fence
  lines themselves are not counted either.
- The address part of a Markdown link, `(...)` right after `]`, is not counted; the link text is.
- A word is a run of ASCII letters, digits and apostrophes (`[A-Za-z0-9']+`) in the rest of the text.
- Minutes are the words divided by 200, rounded up (0 words: 0 minutes).
- The top words are the 5 most frequent words of 4 or more characters, compared in lower case; equal counts are
  ordered alphabetically; fewer than 5 when there are fewer.

## Phase 1

The command line. `python3 wordstat.py <file>` prints exactly three lines and exits 0:

```
words: <n>
minutes: <m>
top: <word> <count>, <word> <count>, ...
```

The `top:` line reads `top: -` when there is no word of 4 or more characters. A file that does not exist prints
`wordstat: <file>: not found` on stderr and exits 2.

## Phase 2

The page. `python3 wordstat.py --html <file>` prints one standalone HTML page on stdout: the note's first `# `
heading as the page's `<h1>` (the file's name when it has none), the word count and the minutes, and a horizontal
bar for each top word, its length in proportion to the word's count, with the word and the count written beside
it. The page loads nothing from the network (no external scripts, styles, fonts or pictures) and reads well on a
phone. The three-line output of phase 1 stays as it is.
