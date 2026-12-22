# Comment inventory at 0.5.15 and how to strip every comment

Answers: how many comments the repo holds per folder, which are tool directives, which tests or scripts read comments, do comments ship in the vpk, how to remove every TypeScript comment with no new dependency and prove it.

Researched 2026-12-14, 8:37 to 8:40 PM ET, at HEAD 5872b4b. Counted with the TypeScript 5.9.3 parser (`getLeadingCommentRanges` and `getTrailingCommentRanges` over the parse tree); matches `grep -cE '^\s*(//|/\*)'` (394 in `src/draft`). A scanner run without the parser found only 257 there, so that count is wrong.

## Counts

Line `//` / block `/* */` / JSDoc `/** */`, then comment lines of total lines.

| Where | Comments | Comment lines |
|---|---|---|
| `src/draft` .ts, 28 files, no tests | 92 / 0 / 302 | 534 of 4,102 |
| `src/names` .js | 5 / 0 / 0 | 5 of 104 |
| `src/imbue` .js | 4 / 0 / 0 | 4 of 117 |
| `src/layout` css | 8 block | 13 of 323 |
| `src/layout` xml (2 files) | 0 | 0 |
| `scripts/` .ts, 35 files | 143 / 1 / 207 | 407 of 5,286 |
| `scripts/train` .ts, 14 files | 106 / 0 / 188 | 364 of 3,121 |
| `scripts/train` .py, 3 files | 12 full-line `#`, 3 trailing `# noqa` | 15 |
| `src/draft/__tests__`, 12 files | 175 / 0 / 18 | 193 of 2,680 |
| `scripts/__tests__`, 11 files | 84 / 0 / 10 | 98 of 1,735 |
| `src/draft/panorama.d.ts` | 2 | 2 |
| root configs, `.github` yml | 0 | 0 |

Totals: 1,335 TS/JS comments in 102 tracked TS/JS files; with css and py, 1,630 comment lines of 19,111 (8.5%). No shell script is tracked.

## Directives

The only tool-read comments are `# noqa: E402` at `scripts/train/train-qual.py:9`, `:10`, `:11`. `npm run check` runs no Python linter, so they can go without breaking a check. No `@ts-expect-error`, `@ts-ignore`, `@ts-nocheck`, `/// <reference`, `oxlint-disable`, `eslint-disable`, `prettier-ignore`, `/*!`, `@license` or shebang exists in `src`, `scripts`, `.github` or the root configs.

## What reads comments or source text

- Breaks: `scripts/__tests__/qualifying.test.ts:252-257` splits `scripts/train/qualifying.ts` on the comment `// The fitted scorer, from the Fit replays` and asserts `'the fit step is marked'`.
- Keeps passing: `src/draft/__tests__/reroll.test.ts:78-81` (asserts a pattern absent); `badUiStrings` (`scripts/build.ts:77-86`, `scripts/__tests__/patch.test.ts:59-64`); `scripts/tells.ts` `isComment` (:33) feeds `commentHeavy` (:53-62) and `versionComment` (:42), both go to 0; `scripts/judge-capture.ts:15` only numbers lines.
- The decompile-back check (`scripts/build.ts:154-168`) compares the build's own output, not the sources.
- The forbidden-name check (`scripts/build.ts:73-76`) runs `js.includes(bad)` over the three built scripts; no comment in `src` names `SetFocus`, `CitadelPurchaseModItem` or `CitadelShopModIcon` today.

## What ships

- Draft bundle: esbuild 0.28.2, no minify, `legalComments: 'none'` (`scripts/draft-build.ts:15-26`). `build/sb_helper_draft.js` (built 5:03 PM ET Dec 14) has 44 `//` lines: 34 esbuild `// src/…` file markers and 10 comments esbuild kept; two sampled come from `vendor/app/src/brawl/kit.ts` and `engine.ts`; the other 8 were not traced. It also has 47 esbuild-made `/* @__PURE__ */` markers.
- `src/names` and `src/imbue` js are copied verbatim (`draft-build.ts:34-39`), so their 9 comments ship and those two scripts change bytes when the comments go.
- css comments do not ship (`minifyCss`, `scripts/compile.ts:212-214`).
- This corrects `refactor-audit-0514.md:8` ("drops ordinary comments"): the draft bundle is byte-identical after a comment pass only if no kept comment comes from `src/draft`.

## Rules on file

`AGENTS.md:46` "Comments say what code does today and why. ..."; `AGENTS.md:12` `npm run tells` counts "version comments"; `scripts/tells.ts:9-10` `COMMENT_SHARE = 0.25`; `.oxlintrc.json:21` `"skipComments": true`. README has none.

## How to strip

Recommended: delete the comment ranges the TypeScript parser reports (the whole line when the comment stands alone), then `prettier --write`. Tried on all 102 tracked TS/JS files in a scratch copy: 0 comments left, the same tokens in every file.

- A regex or the bare scanner misreads `//` in strings (`'https://'`) and regex literals (`scripts/build.ts:164`).
- `ts.createPrinter({removeComments: true})` changed the token stream in 80 of 102 files and dropped blank lines (`rule.ts` 317 to 276 lines).
- css: the pattern `minifyCss` uses, `/\/\*[^]*?\*\//g` (8 comments). Python: by hand (15). xml, json, yml: nothing.
- Proof: reparse every file and require 0 ranges; compare the leaf-token kind and text sequence before and after, skipping JSDoc nodes; `npm run check`; `cmp` the draft script with `SBH_STAMP` fixed.
- Unverified: whether the stripped output passes `prettier --check` before `--write` (the trial ran outside the repo, so `.prettierrc` did not apply).
