# Rewording past commit subjects on terminal-pet main: what it touches and how (2026-12-15)
Answers: what a commit message rewrite and force-push of main touches (tags, releases, branches, hashes written in files), which tool keeps trees, authors, dates and trailers, how to prove only messages changed.

Researched 2026-12-15 2:10-2:11 AM ET, read-only.

## State of the repo
- Remote `origin` https://github.com/Gidntsquia/terminal-pet.git; local `main` = `origin/main` = a6f9ed0. The remote has only `main` and two tags. Public, 0 forks, 0 stars.
- Local branches: `main`, 36 `r13/*`, 5 `loop/r*-c*`, `slowpoke` (worktree `/home/jaxon/files/terminal-pet-slowpoke`, 6d536af, off main at 0b91570, 1 commit of its own). They hang off old main hashes.
- Tags: v0.2.0 -> 2fd8f67 (the one merge commit, "Merge old remote history (kept the current tree)") on both sides. v0.1.0 is 00cddf2 locally and 15f2e11 on the remote (same subject and date; main has two roots, 7837af5 and c8a61fa). Two GitHub releases.
- `.github/workflows/release.yml` runs only on `push: tags: ['v*']`: force-pushing `main` starts nothing; re-pushing a moved tag rebuilds and re-uploads that release's asset.

## Counts on main
256 commits; 67 subjects match `round|candidate|judge` (case-insensitive); 114 are over 72 characters; 131 match either; 1 merge; 251 Co-Authored-By lines.

## Hashes written down
- AGENTS.md: 1343c9a, 52cc698, ad8895e, cfc7eca. `scripts/capy_panel.py`: 5 lines, among them `a05fd1a` at :951 (`baseline()` runs `git diff --stat a05fd1a HEAD`). `scripts/capy_roto.py`: 1. README and wiki: none.
- Gitignored `plans/r13/state.json` (`kept.sha` ad8895e) and `results.tsv` (57 hashes, 26 on main) are read back: `consts_at(ref)` :781-792 (`git show`, empty text on failure, so a lost hash fails silently), `import_old()` :866, `rejudge()` :1091, `judge_round()` :1060.

## How to reword
- `git rebase -i --root --rebase-merges`: manual for 131 commits, two roots and a merge, new committer dates.
- `git filter-branch --msg-filter`: deprecated, slow.
- `git filter-repo --refs main --message-callback` (installed, a40bce548d2c): keeps trees, parents, authors and both dates, changes only the subject from a mapping, leaves other branches and tags alone; needs `--force` outside a fresh clone and removes `origin` (add it back). Recommended.
- Reword nothing at or before 2fd8f67 and both tags keep their commits, so no release build runs.
- Keep the old `main` under a local backup ref so `results.tsv`, `state.json` and the `r13/*` branches still resolve.
- Push: `git push --force-with-lease=main:a6f9ed0 origin main`.

## Proof that only messages changed
`git log --reverse --format='%T %an %ae %ad %cn %ce %cd'` on the backup ref and on `main` are equal; so are `git log --format='%(trailers:only,unfold)'`; `git rev-list --count` gives the same number on both.
