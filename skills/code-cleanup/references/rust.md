# Rust: practices, tools, proof

## Rules

1. A large module becomes `name.rs` with a folder `name/`, not `mod.rs`.
   https://doc.rust-lang.org/book/ch07-05-separating-modules-into-different-files.html
2. Unit tests in a `tests` module beside the code; a long one in `name/tests.rs`. https://doc.rust-lang.org/book/ch11-03-test-organization.html
3. Standard casing of names. https://rust-lang.github.io/api-guidelines/naming.html
4. Expected failure returns `Result`; `expect` says why it cannot fail; `unwrap` is for tests and examples.
   https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html
5. A lint is suppressed with `#[expect(lint, reason = "...")]`. https://doc.rust-lang.org/reference/attributes/diagnostics.html
6. A `#[must_use]` value is not dropped with `let _ =`.
   https://rust-lang.github.io/rust-clippy/stable/index.html#let_underscore_must_use
7. `map_err` keeps the original error. https://rust-lang.github.io/rust-clippy/stable/index.html#map_err_ignore
8. No `Option` or `Result` on a private function that never fails.
   https://rust-lang.github.io/rust-clippy/stable/index.html#unnecessary_wraps
9. Line comments, in full sentences. https://doc.rust-lang.org/style-guide/index.html#comments
10. In a program, `pub(crate)` for what only the crate uses, because the compiler reports no dead code behind `pub`.
    https://doc.rust-lang.org/rustc/lints/listing/allowed-by-default.html#unreachable-pub

Not mechanically: the `restriction` or `nursery` groups as a whole (https://doc.rust-lang.org/clippy/usage.html);
`cognitive_complexity` as a gate; `unwrap_used` in tests; `as` in float-to-integer maths, which has no `TryFrom`; `missing_docs` on a
program; a fixed cap on file length (well-kept terminal programs ship files of 2,500 lines, and the Book names no number).

## Tools

| Command | Finds |
|---|---|
| `cargo clippy --all-targets -- -W clippy::too_many_lines -W clippy::let_underscore_must_use -W clippy::map_err_ignore -W clippy::unnecessary_wraps -W clippy::allow_attributes_without_reason` | big functions, dropped results, lost errors, needless wraps |
| `cargo clippy -- -W dead_code -W unused -W unreachable_pub` | dead code, and what hides behind `pub` |
| `npx jscpd --format rust src` | duplicates |
| `cargo fmt --check` | layout |

`cargo machete` and `cargo shear` find unused dependencies and each need an install.

## Proof

`cargo rustc --release -- --emit=mir -C codegen-units=1` before and after; with the `file.rs:line:col` positions replaced, a comment
or layout change gives the same file. https://doc.rust-lang.org/rustc/command-line-arguments.html#option-emit . The program file
itself differs as soon as a line moves. A real refactoring can change this output harmlessly; then tests and recorded outputs decide,
such as a hash of each drawn frame at a fixed seed.

## Only a reader finds

`s.parse().unwrap_or_default()` on what the user typed, which hides their typing mistake; `.ok()` that drops an error; a trait with one
implementation and no test double; a `_ => return` arm after every variant is matched; an environment variable read for a debug view
nobody opens.
