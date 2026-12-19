# Proving that a cleanup changed nothing

Contents: record first · what counts as the same · order of the work · commits · the fresh reader · what went wrong in earlier cleanups

## Record first

1. Run the project's own tests at the starting commit and keep the result, with what already fails: only a new failure counts.
2. For each part, run its real commands at the starting commit and keep stdout, stderr, the exit code and the files written. Choose
   the inputs that reach the branches the cleanup will touch: a good one, a wrong one, an empty one.
3. Run each twice at the starting commit. What differs between the two (times, process ids, commit ids, temporary paths) is replaced
   by a fixed word before comparing; anything else that differs needs a fixed clock or seed.
4. Record in a scratch home folder and a scratch copy of the data, so that neither run meets the user's files.
5. Keep the recordings under `plans/cleanup/<part>/before/` and `after/`; they are evidence and no new tests.

A part with no test and no output that can be recorded gets two kinds of change only: deleting code proven dead, and comments.

## What counts as the same

- The same commands after the change give the same files: `diff -r before after`. Each line that differs is explained by a named bug
  fix or a moved path, or it is a mistake.
- A comment-only or layout-only change leaves the same syntax tree or token stream; the language's reference file names the command.
- A split leaves the same set of functions, except those the commit names.
- A test is not edited in the commit that changes the code it checks.
- An older, larger test suite in git can run over both versions from a scratch copy. Run it on the starting commit first.

Not to change without the user's word: command names, flags, exit codes, output lines other programs read, environment names, saved
file formats, public interfaces, names that sibling projects import.

## Order of the work

The parts: dead files first, then one program after another, the code others import before the code that imports it, test code
last, because it is the net under the rest. Inside a part:

1. Dead code and duplicates.
2. Each bug alone, its message naming the input that shows it, because this is the one change of behaviour that is meant.
3. Hidden errors, each looked at for who must know of the failure; wasted work.
4. The split. The layout and the names of the whole are settled before the first file moves.
5. The formatter, alone in its commit, its id in `.git-blame-ignore-revs`.
6. Comments, by hand.

Refactoring and behaviour go in separate commits, with tests or recordings before the first one.
https://google.github.io/eng-practices/review/developer/small-cls.html

## Commits

- One kind of change each, with a subject that says what the code is like now, never "round 3" or "audit item 12".
- Checks after each; a red commit is reverted alone.
- `git add` names its paths, and uncommitted work found at the start is never swept in or thrown away (`git checkout -- .` does that).
- Work in a git worktree or a branch when the user's tools run from the same folder, so that a half-finished split is never live.
- Pushed part by part. Work that waits unpushed goes out all at once later, with whatever else was waiting.

## The fresh reader

A linter's count reaches zero while the code still reads badly, so a new session that knows nothing of the change reads each part:

1. Copy the part to a scratch folder and plant 3 faults of different letters in it; write down where.
2. Start a session in that copy with read-only tools. It gets the checklist and the list of files, with no word of plants, of the
   change or of the plan, and answers `file:line | letter | what is wrong | fix` or `clean`.
3. A read that misses a plant counts for nothing: new plants and a new session. After two misses the part is read in halves.
4. Each real finding is fixed or stands with its reason. One that asks for a new layer, a test or a check for an impossible case
   stands.

Then the user reads one page: the folders then and now, a few places before and after, what was deleted, which bugs were fixed.

## What went wrong in earlier cleanups

- Rounds of candidates scored by a judge took a day and a half and the user still found the code machine-made, because the judge
  saw one file at a time and never the names, the folders or the scripts.
- Big files split before the layout was planned were named badly and split again.
- Removing comments in the same commit as a reformat could not be proven, and was undone.
- A list of claims about quality told the user nothing; a page of then and now did.
