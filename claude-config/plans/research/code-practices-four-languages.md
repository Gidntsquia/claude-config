# Best practices, tools and no-change proofs for TypeScript with JavaScript, Rust, C# and GDScript
Answers: which sourced rules, which tools with exact commands, how to prove a cleanup changed nothing, and what only a reader finds, for TypeScript, JavaScript, Rust, C# and GDScript (Godot 4)

Read and run 1:04-1:07 PM ET, 2026-12-19. Fault numbers are those of `ai-code-faults.md`. "My example" and "my judgement"
mark what has no page behind it.

## TypeScript and JavaScript

Rules (all from https://google.github.io/styleguide/tsguide.html, anchor after each):

1. Named exports only. `#exports`
2. Export only what other modules use. `#export-visibility`
3. No `any` without a written reason; prefer a specific type or `unknown`. `#any-type`
4. No `as` or `!` without an obvious or stated reason. `#type-and-non-nullability-assertions`
5. No `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`. `#ts-ignore`
6. An empty catch needs a comment saying why. `#empty-catch-blocks`
7. Assume thrown values are `Error`; no defensive handling of others. `#catching-and-rethrowing`
8. `===`, not `==`. `#equality-checks`
9. Past about 40 lines, consider splitting. `#function-length`
10. No comments restating name and type. `#make-comments-that-actually-add-information`
11. Style changes go in their own commit. `#reformatting-existing-code`

Not mechanically: restyling old files (the guide: "unnecessary churn"); 40 lines ("no hard limit"); default exports a
framework requires; `==` to `===`, and removing `!` or `as`, without checking the types (last three: my judgement).

Tools (none on PATH; all run here through npx, Node 24.20.0):

| Command | Finds |
|---|---|
| `npx prettier --check .` (3.10.3) | layout |
| `npx -p oxlint -p oxlint-tsgolint oxlint --type-aware -D typescript/no-floating-promises -D typescript/no-unnecessary-condition -D typescript/no-explicit-any -D no-empty` (1.98.0) | faults 1, 10, 13; with `complexity` and `max-lines-per-function` also 3 |
| `npx -p typescript tsc --noEmit --noUnusedLocals --noUnusedParameters` (7.1.2) | fault 4 |
| `npx knip` (6.57.0; not `--fix`) | fault 4: unused files, exports, dependencies |
| `npx jscpd --format typescript,tsx,javascript .` (5.4.4) | fault 2 |

typescript-eslint 8.76.0 supports TypeScript `>=4.8.4 <6.1.0`, so not 7
(https://typescript-eslint.io/users/dependency-versions/).

Proof: emit with `removeComments` to two folders, before and after, then `diff -r`. Seen here: identical after a comment
edit and after a type edit. Run `tsc --noEmit` too, since emitted JavaScript hides type changes.

A reader only (my examples): `catch (e) { return null; }` (oxlint and Biome reported only the unused `e`);
`const getUser = (id) => userService.get(id)` with one caller; `if (items === undefined)` on `items: string[]`, kept where
the data comes from JSON or untyped callers.

## Rust

Rules (C = https://rust-lang.github.io/rust-clippy/stable/index.html; 1-5 and 7 come from the terminal-pet project's
research file, of whose pages only the panic chapter was opened again):

1. Split large modules into `name.rs` plus `name/`, not `mod.rs`. https://doc.rust-lang.org/book/ch07-05-separating-modules-into-different-files.html
2. Unit tests in a `tests` module in the same file. https://doc.rust-lang.org/book/ch11-03-test-organization.html
3. Standard name casing. https://rust-lang.github.io/api-guidelines/naming.html
4. Expected failure returns `Result`; `expect` states why it cannot fail. https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html
5. Suppress with `#[expect(lint, reason = "...")]`. https://doc.rust-lang.org/reference/attributes/diagnostics.html
6. Do not discard a `#[must_use]` value with `let _ =`. C#let_underscore_must_use
7. Line comments, full sentences. https://doc.rust-lang.org/style-guide/index.html#comments
8. Keep the original error in `map_err`. C#map_err_ignore
9. No `Option` or `Result` on a private function that never fails. C#unnecessary_wraps
10. Look at very long functions. C#too_many_lines

Not mechanically: the `restriction` or `nursery` groups as a whole (https://doc.rust-lang.org/clippy/usage.html);
`cognitive_complexity` as a gate; `unwrap_used` in tests; `as` in float-to-integer maths; `missing_docs` on a binary.

Tools (on this machine: cargo 1.99.0, clippy 0.1.99, rustfmt 1.10.0):

| Command | Finds |
|---|---|
| `cargo fmt --check` | layout |
| `cargo clippy --all-targets -- -W clippy::too_many_lines -W clippy::let_underscore_must_use -W clippy::map_err_ignore -W clippy::unnecessary_wraps` | faults 3, 10, 1, 14; rustc's own `dead_code` finds 4, and missed two unused `pub fn` in a binary's `main.rs` here |
| `npx jscpd --format rust src` | fault 2 (format listed, not run on Rust) |
| cargo-machete 0.10.1 or cargo-shear 1.14.1 | unused dependencies; neither installed, not run |

Proof: `cargo rustc --release -- --emit=mir -C codegen-units=1`, replace `file.rs:line:col` positions, compare hashes.
Seen here: the same after adding comment lines, different after a code edit. Comparing the raw binary fails once lines
shift. A real refactor can change MIR harmlessly; then the tests decide.

A reader only (my examples): `s.parse().unwrap_or_default()` (clippy pedantic stayed silent); a trait with one
implementation and no test double; a `_ => return` arm after every variant is matched.

## C#

Rules (S = https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions ; R =
https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/coding-style.md ; Microsoft's pages were read as their
GitHub sources):

1. Catch only what you can handle; no bare `Exception` without a filter. S
2. Rethrow with `throw;`, not `throw ex;`. https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca2200
3. `using` instead of `try`/`finally` that only disposes. S
4. Async/await for I/O. S
5. `var` only when the type is plain from the right-hand side. S
6. Language keywords (`string`, `int`), not `String`, `Int32`. S
7. State visibility; `readonly` where possible. R
8. Internal and private types `static` or `sealed` unless derived from. R
9. `nameof(...)` instead of a string. R
10. Comments on their own line; XML comments on public members. S
11. A file with its own consistent style keeps it. R

Not mechanically: S was written for Microsoft's samples, and the runtime's rules differ; LINQ rewrites (S warns that
`IQueryable` to `IEnumerable` changes how a query runs); sealing or removing types reached by reflection, dependency
injection or serialisation (my judgement); XML comments on everything.

Tools (`dotnet` is not on this machine, so none was run; current SDK 11.0.101):

| Command | Finds |
|---|---|
| `dotnet format --verify-no-changes --severity warn` | layout and style |
| `dotnet csharpier check .` (1.4.3) | layout; it compares syntax trees itself |
| build with `EnforceCodeStyleInBuild=true`, `.editorconfig` raising IDE0005, IDE0051, IDE0052, IDE0060, CA1031, CA1502 to warning | faults 4, 1, 3 (CA1031 and CA1502 are off by default) |
| `roslynator find-symbol <solution> --unused` (1.0.2; not `--remove`) | fault 4 |
| `jb inspectcode <solution> -o=<file>` (2026.3.2) | several |
| `npx jscpd --format csharp .` | fault 2; works without dotnet |

One-shot without installing: `dotnet tool exec <package>`, which needs the SDK.

Proof: build, then compare `ilspycmd -il` output (11.3.0.10298) before and after, plus the tests. Do not count on equal
DLLs after a comment edit: deterministic builds promise identical bytes only for identical inputs, and source files are
inputs.

A reader only (my examples): `catch (Exception ex) { _logger.LogError(ex, "failed"); return null; }`; `IFooService` with
one `FooService` that only forwards to a repository; `if (x == null)` on a non-nullable private parameter.

## GDScript (Godot 4)

Rules (all from https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html, read as its
GitHub source, except 11):

1. One statement per line; ternary excepted.
2. snake_case files, functions, variables; PascalCase classes and nodes; CONSTANT_CASE constants.
3. Leading `_` on private members and overridable methods.
4. Signals in the past tense.
5. Order: signals, enums, constants, exports, variables, `@onready`, then methods.
6. No member variable used in only one method.
7. Declare locals next to first use.
8. `:=` when the type is plain on that line, otherwise write it.
9. `and`/`or`/`not`; no needless parentheses.
10. Comments on their own line; `#` with no space marks disabled code.
11. No side effects inside `assert`; release builds skip it. https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html

Not mechanically (the guide calls its rules not "hard rulebooks"; the rest is my judgement): renaming exported variables,
nodes, signals or handlers, because `.tscn` files and string calls use the names; reordering variables whose initial values
depend on each other; removing unused callback parameters (prefix `_`); typing everything at once.

Tools (`godot` is not on this machine; latest 4.8-stable):

| Command | Finds |
|---|---|
| `uvx --from gdtoolkit==4.8.0 gdformat --check .` | layout (run here) |
| `uvx --from gdtoolkit==4.8.0 gdlint .` | faults 3 (returns, argument count) and 4 (unused argument, variable); missed an unused private member here |
| `uvx --from gdtoolkit==4.8.0 gdradon cc .` | fault 3 |
| Godot's `debug/gdscript/warnings/*` | `unused_private_class_variable`, `unused_signal`, `unreachable_code` are on (4); turn on `untyped_declaration`, `unsafe_method_access`, `return_value_discarded` (10) |
| GDQuest gdscript-formatter 0.28.0 | not run; its linter has a `private-access` rule (12) |
| `npx jscpd --format gdscript .` | fault 2 (run here) |

No finder of unused functions across a project was found: grep `.gd`, `.tscn` and `.tres`.

Proof: compare `gdparse -p` trees without the file-name line. Seen here: the same after gdformat and after a comment edit,
different after a code edit. Then `godot --headless --path . --import`, `--check-only --script <file>`, and a run with
`--quit-after <n>`.

A reader only (my examples): `if file == null: return` without `FileAccess.get_open_error()`; an autoload that only
re-emits another node's signal; `if $Sprite != null` (`get_node` already reports an error for a missing node).

## Unverified

- The C# commands and the IL comparison on a real project: `command -v dotnet` → none, 1:04 PM ET.
- Godot's headless checks, and whether `--check-only` copes with autoloads: `command -v godot godot4` → none, 1:04 PM ET.
- A C# replacement for ReSharper's dupFinder: the tools page names only `inspectcode` and `cleanupcode`, 1:05 PM ET; jscpd stands in.
- C# guidance on nullable references: `curl https://raw.githubusercontent.com/dotnet/docs/main/docs/csharp/nullable-references.md` → 404, 1:07 PM ET.
- cargo-machete and cargo-shear: not run, they need `cargo install`, 1:06 PM ET.
