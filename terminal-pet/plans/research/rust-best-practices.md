# Rust best practices from official sources, and how hand-written Rust terminal programs look (2026-12-15)
Answers: what official Rust sources say on module layout, tests, naming, docs, comments, errors, casts, lints, and how human-written Rust terminal apps are laid out and commented, which practices fit terminal-pet and which not to apply mechanically.

Researched 2026-12-15 2:03-2:05 AM ET (web, shallow clones, `cargo clippy --explain`).

## Official sources
- Modules: "When modules get large, you might want to move their definitions to a separate file"; `mod.rs` is the "older style"; the Reference: "It is encouraged to use the new naming convention" (`name.rs` + `name/`). https://doc.rust-lang.org/book/ch07-05-separating-modules-into-different-files.html , https://doc.rust-lang.org/reference/items/modules.html
- Tests: "You'll put unit tests in the src directory in each file with the code that they're testing. The convention is to create a module named tests in each file"; integration tests in `tests/`. https://doc.rust-lang.org/book/ch11-03-test-organization.html
- Naming (C-CASE, RFC 430): constants `SCREAMING_SNAKE_CASE`; no official rule against numbered names. https://rust-lang.github.io/api-guidelines/naming.html
- Documentation: C-CRATE-DOC and C-EXAMPLE are library guidance; `missing_docs` is allow-by-default. Nothing binds a binary crate whose only public item is `cli()`. https://rust-lang.github.io/api-guidelines/documentation.html
- Comments (Style Guide): "recommendations only"; "Prefer line comments"; "Comments should usually be complete sentences". No official source requires or forbids comments. https://doc.rust-lang.org/style-guide/index.html#comments
- Errors: `unwrap`/`expect` fine "In situations such as examples, prototype code, and tests"; "when failure is expected, it's more appropriate to return a Result"; `expect` with the reason in its text where logic rules out `Err`. https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html
- Casts: the four cast lints are pedantic ("This is expected behavior"); there is no `From`/`TryFrom` from float to integer, so `as` is the standard choice in pixel math. https://doc.rust-lang.org/reference/expressions/operator-expr.html#numeric-cast
- Visibility: `unreachable_pub` is an opt-in lint; nothing more is asked of a binary.
- Function length: `too_many_lines` is pedantic with a configurable threshold. `cognitive_complexity`: "left in restriction so as to not mislead users into using this lint as a measurement tool".
- Suppressions: `#[expect(lint, reason = "...")]` is the documented form; `allow_attributes_without_reason` (restriction). https://doc.rust-lang.org/reference/attributes/diagnostics.html
- Lint groups: "The restriction category should, emphatically, not be enabled as a whole"; pedantic is "really opinionated"; nursery is "still under development". https://doc.rust-lang.org/clippy/usage.html
- Unverified: no official page on magic numbers was found (not searched further).

## Measured hand-written projects
- ratatui (2fef8c3): table.rs 3,131 lines, layout.rs 3,066; tree 24.3% comments (a library, mostly `///`); example apps 6-7%; `[workspace.lints.clippy]` pedantic at warn with the four cast lints allowed.
- bottom (744d547): app.rs 2,531 lines at 4.1% comments; tree 9.1%; inline `cfg(test)` plus `tests/`; `[lints.clippy]` denies `todo`, `unimplemented`, `unwrap_used`; clippy.toml `cognitive-complexity-threshold = 100`, `allow-unwrap-in-tests = true`.
- gitui (d7214ec): app.rs 1,229 lines at 2.3%; strings.rs 1,959 lines with 0 comments; tree 4.5%; inline test modules.
- terminal-pet: 17,540 hand-written lines at 8.1% comments (784 `///`, 34 `//!`, 594 `//`), between gitui and bottom: the density is not out of line, the content (round and judge history) is.
- Hand-written reference files, MIT, fdehau/tui-rs (archived): `examples/user_input.rs` (192 lines, last commit 2021-12-23), `examples/demo/ui.rs` (429 lines, 2 comment lines, 2021-11-11), `src/widgets/gauge.rs` (313 lines, 2021-06-16). https://github.com/fdehau/tui-rs

## The audit's tells against these sources
- Fine: 884 `as` casts; tests in the same file; files of 2,500 lines (ratatui and bottom ship them; the Book gives no number).
- Taste: `use` inside functions; banners; 387-line drawing functions; an `#[allow]` without a reason.
- Fault: a bad `--seed` silently ignored (lib.rs:65, :101); change-history and tuning-history comments.
- `unwrap()` outside tests: prefer `expect("why")`.

## Does comment-free Rust read as hand-made
Hand-written terminal apps comment sparsely (gitui 4.5%, files at 0-2%), but every measured project has some `///` on structs and key functions. A crate with no `///` and no `//!` at all is unusual, not alarming, for a binary. Three forms: (a) no comments at all; (b) one `//!` line per module and `///` on key types, no line comments; (c) sparse reason-only comments as gitui and bottom. (a) meets the owner's "no comments"; (b) is the most common human pattern.

## Practices in order of visibility on GitHub
1. No history comments, no "(round 12)" generated-file header (capybara.rs:46-72, capybara_art.rs, the header writer at capy_parts.py:2862).
2. File and module names say what they hold; `name.rs` + `name/`, no `mod.rs`.
3. Files no larger than their seams (the six over 1,600 lines).
4. Tests in a sibling `tests.rs` (dog.rs's 1,383 lines); capybara dump tools out of the test module.
5. No banners (33).
6. No numbered names (`HEAD_028`).
7. One copy of `hash`, `tri`, `shade`, `smooth`.
8. CLI errors not swallowed (`--seed`).
9. `expect("reason")` over `unwrap()` outside tests (`unwrap_used` with tests allowed).
10. Suppressions carry a reason (social.rs:31).
11. Long functions broken where a seam exists (`capy_update` 266, `run` 161 first).
12. Imports at the top of the file.
13. No debug env hooks.
14. `pub(crate)` for everything but `cli()`, done last (the pin needs the public API).
15. A `[lints]` table in Cargo.toml.

## Not to apply mechanically
Replacing `as` in pixel math; forcing drawing routines under 100 lines; gating on `cognitive_complexity`; enabling restriction or nursery wholesale; `unwrap_used` in tests; `missing_docs` on a binary; `unreachable_pub` before the pin is retired; moving capybara constants out of `capybara.rs`/`capybara_art.rs` (capy_panel.py:117, :781-792 parses those files); hand edits to `capybara_frames.rs`.

Recommended lint table (ratatui's and bottom's pattern): `[lints.clippy]` pedantic at warn with priority -1, the four cast lints allowed, `too_many_lines` with a clippy.toml threshold above the drawing routines, plus `allow_attributes_without_reason` and `unwrap_used` (tests allowed) from restriction.
