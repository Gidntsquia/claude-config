# TypeScript and JavaScript: practices, tools, proof

## Rules for both

From https://google.github.io/styleguide/tsguide.html (the JavaScript guide, https://google.github.io/styleguide/jsguide.html, says
the same where it speaks of the matter):

1. Named exports, and only what another module uses. `#exports`, `#export-visibility`
2. An empty catch says why in a comment. `#empty-catch-blocks`
3. Thrown values are `Error`s; no defensive handling of others. `#catching-and-rethrowing`
4. `===`, not `==`, except `== null` for both null and undefined. `#equality-checks`
5. `const` by default, then `let`, never `var`; one variable a declaration, next to its first use.
   https://google.github.io/styleguide/jsguide.html#512-one-variable-per-declaration
6. No cycles between modules. https://google.github.io/styleguide/jsguide.html#343-circular-dependencies-in-es-modules
7. No `eval`, `with` or `new Function`. https://google.github.io/styleguide/jsguide.html#511-disallowed-features
8. Past about 40 lines, see whether a function splits without harm. `#function-length`
9. No comment that restates a name or a type. `#make-comments-that-actually-add-information`
10. Style changes go in their own commit. `#reformatting-existing-code`
11. A file is named with a noun for what it holds; files sharing a prefix become a folder; tests carry the module's name. `util`
    and `common` "provide clients with no sense of what the package contains". https://go.dev/blog/package-names

## Rules for TypeScript

12. No `any` without a written reason; a specific type, or `unknown`. `#any-type`
13. No `as` or `!` without an obvious or stated reason. `#type-and-non-nullability-assertions`
14. No `@ts-ignore`, `@ts-expect-error` or `@ts-nocheck`. `#ts-ignore`
15. No annotation where the type is plain from the value. `#type-inference`

Not mechanically: restyling old files ("unnecessary churn", the guide says); 40 lines ("no hard limit"); default exports a framework
asks for; `==` to `===`, or taking out `!`, `as` or a null check, without looking at what the value can be: data from JSON or an
untyped caller does not keep to its type.

## Tools

Through `npx`, with no new dependency; a linter the project already has comes first.

| Command | Finds |
|---|---|
| `npx -p typescript tsc --noEmit --noUnusedLocals --noUnusedParameters` | unused locals and parameters; `--allowJs --checkJs` for JavaScript |
| `npx knip` (without `--fix`) | unused files, exports and dependencies |
| `npx -p oxlint -p oxlint-tsgolint oxlint --type-aware -D no-empty -D typescript/no-floating-promises -D typescript/no-unnecessary-condition -D typescript/no-explicit-any` | swallowed errors, unchecked promises, needless checks |
| `npx oxlint -D complexity -D max-lines-per-function -D max-depth` | where the big functions are |
| `npx jscpd --format typescript,tsx,javascript .` | duplicates |
| `npx prettier --check .` | layout |

https://oxc.rs/docs/guide/usage/linter/rules.html , https://knip.dev . knip calls an entry point it does not know unused: look at
the package's scripts, HTML files and configuration before deleting.

## Proof

Types and comments: `npx -p typescript tsc --removeComments --noEmit false --outDir <folder>` before and after, then `diff -r` of the
two folders, plus `tsc --noEmit`, because the emitted JavaScript hides a change of types. JavaScript: the same with `--allowJs`. A
bundle the project ships is built twice and compared as well.

## Only a reader finds

`catch (e) { return null; }`, of which linters report only the unused `e`; `const getUser = (id) => userService.get(id)` with one
caller; `if (items === undefined)` on a value the line above set; `data ?? []` that turns a failed request into an empty list.
