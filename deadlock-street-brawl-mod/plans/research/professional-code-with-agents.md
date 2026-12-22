# Making an agent-written code base read as professionally designed

Answers: How to make an AI-agent-written code base feel professional and human written, why code that passed a per-file judge still reads as AI made, how human TypeScript mods and tools are laid out, file naming rules, design tools for TypeScript, how to judge "feels professional", which earlier cleanup practices to keep or reverse.

Researched 2026-12-15, about 2:25 PM ET, at 828fb96. Earlier files this builds on: `vibe-code-tells.md`, `code-judge.md`, `code-judge-sources.md`, `human-check-of-judge.md`, `comment-removal-evidence.md`, and terminal-pet's `human-made-code-standard.md`.

## Repo state

118 commits, all from 2026-12-11 on, 107 with a Co-Authored-By trailer; commit subjects have a median of 99 characters, the longest 689. `src/draft/` is flat (28 .ts plus 2 .d.ts); `scripts/` has 38 top-level entries and 18 in `train/`. 17 source files are under 60 lines. Test files are named by topic, not module (`core.test.ts`, `hero-letters`, `reads-and-pills`, `signs-and-rows`, `madeup.ts`). `panel.ts` has 24 exports; `step.ts` has 15 imports.

## What Anthropic's docs say

Claude Code best practices (https://code.claude.com/docs/en/best-practices, fetched 2026-12-15):

- CLAUDE.md "works best when it only holds what Claude couldn't work out from the code itself"; listed as outdated advice: "Describe your architecture and file layout in CLAUDE.md".
- Reference code: "follow the pattern in HotDogWidget.php"; "If you already have the thing Claude needs, hand it over instead of describing it".
- Spec first, then "start a fresh session to build from it"; a fresh subagent reviews against the spec, "skip style".
- "If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook"; "keep the enforced set small".
- `/code-review` checks a diff for bugs, not design. There is no bundled `/simplify`.
- Unverified: an Anthropic engineering post on the design quality of agent-written code bases (WebSearch found none).

## Measurements of AI-written code

- arXiv 2510.03029 (Oct 2025, Java): smells up 63% against professional solutions; implementation smells +73%, design smells +21%.
- arXiv 2603.27130 (Mar 2026, real repositories): AI-human differences on code-level metrics "rather small".
- arXiv 2507.00788 (Jul 2025, 151 developers): no systematic maintainability difference.
- GitClear 2020 to 2024: copy-paste lines 8.3% to 12.3%; refactoring 25% to under 10%.
- No study measured over-abstraction, file sprawl or file naming.

## Reference repos

1. ModDota/TypeScriptAddonTemplate (https://github.com/ModDota/TypeScriptAddonTemplate): a Panorama TypeScript mod template. `content/panorama/{layout,styles}/`, `scripts/{install,launch,utils}.js`, `src/common/`, `src/panorama/{hud,manifest}.ts`, `src/vscripts/{abilities,lib,modifiers}/`. Split by runtime, then by game concept; assets apart from `src/`; three small scripts.
2. ModDota/dota-data (https://github.com/ModDota/dota-data): extract-then-publish pipeline for a Source 2 game. `build/` holds the pipeline with a folder per data kind (`index.ts`, `types.ts`, `data.ts`); `src/` the library (`schemas/`, `localization/`, `utils/`); `test/` at the top mirrors `schemas/`.
3. egoist/tsup (https://github.com/egoist/tsup): `src/` mostly flat, files named for what they hold (`options.ts`, `load.ts`, `log.ts`, `errors.ts`); prefix groups are folders (`src/esbuild/`, `src/plugins/`); `test/` named by feature.
4. privatenumber/tsx: deeply nested; recent history may not be purely human. Nesting example only.

Common pattern: noun file names; a prefix family becomes a folder; the top level is split by runtime or deliverable; one small `scripts/` folder; a small `utils` does appear in every one. None has an AGENTS.md, a tells counter or wiki-only notes. No human-written Deadlock or Panorama TypeScript mod of this size was found.

## Style guides

- Google TypeScript Style Guide: named exports only; "minimize the exported API surface"; names "descriptive and clear to a new reader"; look at a function over about 40 lines. It sets no folder structure.
- TkDodo, "The Vertical Codebase" (2026-04-13): "Code that changes together should live together".
- Kent C. Dodds, "Colocation": tests sit beside what they test.
- Go blog, "Package names": names are "simple nouns"; `util`, `common`, `misc` "provide clients with no sense of what the package contains"; member names "need not repeat the package name".
- matklad, ARCHITECTURE.md: a short codemap that answers "where's the thing that does X?".

## Tools

Local Node is v24.20.0; AGENTS.md says Node 20+.

- oxlint 1.97.0 (installed) already has `complexity`, `max-lines`, `max-lines-per-function`, `max-depth`, `max-params`, `max-statements`, `import/no-cycle`, `import/max-dependencies`.
- knip 6.56.0 (Node ^20.19 or 22.12+): unused files, exports, dependencies.
- jscpd 5.4.3 (Node 18+): duplicate blocks.
- dependency-cruiser 18.9.1 needs Node 22+, so not Node 20.
- madge and ts-prune are stale. eslint-plugin-boundaries under oxlint is unverified.

## Design document first

No measured study shows that an ARCHITECTURE.md or ADRs improve agent-written structure; the evidence is practitioners' reports (O'Reilly Radar 2026-10-02: decision records "give coding agents durable project context", but agents follow them "even more rigidly than a human would"; Mike Mason 2026-01-22 quoting Anthropic: "Agents should plan, then act").

## A. Approaches

| Approach | Backing | Weakness |
| --- | --- | --- |
| Design-first: target tree and a short ARCHITECTURE.md agreed before code moves | Anthropic "plan, then act"; spec-then-fresh-session; matklad | no measured effect; agents follow it rigidly |
| Reference-driven: match a named human repo | "hand it over instead of describing it" | no reference of the same kind and size |
| Tool-enforced: cycles, dead code, duplicates, size in the check | "rules with no exceptions go in hooks" | cannot see names or shape |
| Whole-repo LLM judge | none new | lenient; "will always find something" |
| Rewrite the worst modules from a spec | same as design-first; golden and yardstick pin behaviour | cost |
| Fewer lines as the target | none | easy to game |

Recommended: design-first with the reference repos, then tools. The target tree and naming rules are agreed with the user first (after dota-data and tsup: top level by deliverable, prefix groups as folders, tests named after modules); moves go one folder at a time under golden and yardstick; knip, jscpd, `import/no-cycle` and `max-lines-per-function` join `npm run check`.

## B. Why it still reads as not human written

The per-file judge saw no names, folders, tests or history. Signs above the file level here:

1. Folder shape: 28 flat files in `src/draft`, 38 entries in `scripts/`, with prefix families left flat (`pip-*`, `bonus*`, seven `report-*`, five `kv3*`, `drafts-*`, `yardstick-*`).
2. Vague or near-synonym names: `data`, `model`, `types`, `state`, `shipped`; `draw` (deals cards) beside `plates`, `display`, `panel` (which draw); `fit`, `fitted`, `fit-pairs`; `lib.ts`, `slim.ts`; `step`, `call`.
3. Tests named by topic, not module.
4. Many tiny files: 17 under 60 lines.
5. Process apparatus in the repo: AGENTS.md, `tells.ts`, `comments.ts`, `judge-capture.ts`, `old-rules.ts`.
6. History: 118 commits in 5 days, long subjects.
7. Zero comments everywhere; no measured human repo has none.

Reviewers name metadata first (trailers, commit prose), then naming drift. Folder shape as a tell is inferred from the reference repos, not sourced.

## C. How to judge "feels professional"

1. The user reads a one-page tour: the tree with one line per folder and file, plus 2 sample files. About 10 minutes; the only check against his taste.
2. Side-by-side trees, ours against dota-data and tsup; ask "which would you rather navigate".
3. Whole-repo judge on the tree, import graph and 5 sampled files: about $5 to $15 a run; lenient.
4. Numeric limits (knip 0 unused, no cycles, duplicates under a threshold, function length): free, stable, blind to names.

Recommended: 4 as the guard, 1 as the pass, 2 once before the move, 3 only as an aid.

## D. Naming rules

1. A file is named with a noun for what it holds (`card-deal.ts`, not `draw.ts`).
2. No bare `util`, `lib`, `common`, `misc`, `data`, `model`, `helpers`, `types` at the top of a feature; one small `utils.ts` for true leftovers.
3. Two or more files sharing a prefix become a folder and drop the prefix (`report-md.ts` becomes `report/markdown.ts`).
4. No two near-synonyms in one folder; each word means one idea across the repo.
5. Each test file is `<module>.test.ts`.
6. No file under about 40 lines unless it is an entry point or a `.d.ts`.
7. Top-level folders follow the deliverables (mod, build, report, training); every script is reachable from `package.json`.
8. Entry points are named for what runs (`main.ts`, `cli.ts`); nothing else is named for a step.

Rules 1 to 3, 5 and 6 can be checked by a script.

## E. Earlier practices: keep, change, drop

- Keep: deterministic checks in `npm run check`; no version or plan names in code; no probes; validate at boundaries; one copy of each piece of logic; golden and yardstick as the behaviour pin; the 500/400-line caps, with a floor added.
- Change, the no-comments rule: the researcher advises sparse reason-only comments, since every measured human repo has some. This contradicts the user's Dec 14 choice ("All out").
- Change, `tells.ts`: swap its home-made counts for knip, jscpd and oxlint limits.
- Drop the per-file judge as the design gate.
- Change, AGENTS.md: cut to commands and crash rules; the layout goes in a short ARCHITECTURE.md.
- Change, commits: short imperative subjects; trailers stay.
