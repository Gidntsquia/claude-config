# What makes code read as human made: a general standard with sources (2026-12-15)
Answers: which signs of AI-made code are backed by general sources, what maintainers and Anthropic say, the judge's Wanted text for Rust without modding rules, repo-level signs (README, commits, AGENTS.md), whether removing all comments helps.

Researched 2026-12-15 2:03-2:05 AM ET. Builds on `/home/jaxon/files/deadlock-street-brawl-mod/plans/research/vibe-code-tells.md` and `code-judge-sources.md`.

## Which earlier tells hold in general
- Well sourced: comments that restate the code; code that leads nowhere; one-use helpers; near-duplicates; a helper re-implemented; naming drift; giant functions (Fowler: "Some long methods are just fine"); unrequested flexibility; tests that define the solution; tuning history in place of a named number; leftover temp scripts; bundled commits; verbose prose.
- Backed only by the GameBanana managers, yet true of this repo: change-history comments, a stale version header ("(round 12)" in the frames header), debug scaffolding (`CAPY_IDLE`, `TERM_PET_BLOCKS`).
- Did not hold: deep nesting (arXiv 2605.13280), arXiv 2510.10493, the promptaa.com blog, "code in the wrong place" (Python advice).
- Rust forms of the TypeScript tells: `let _ =`, `.ok()`, `Err(_) =>` swallowing an error; `unwrap_or*` on a value always set; `#[allow]` with no reason.

## Maintainers and studies
- curl: "if someone can spot that the contribution was made with the help of AI, you have more work to do". https://raw.githubusercontent.com/curl/curl/master/docs/CONTRIBUTE.md
- Ghostty: "AI is very good at being overly verbose and including noise that distracts from the main point"; "All AI usage in any form must be disclosed". https://raw.githubusercontent.com/ghostty-org/ghostty/main/AI_POLICY.md
- LLVM and the Linux kernel ask for human review and responsibility and name no style tells.
- Piero Toffanin (2025-06-09): "a perfect or overly descriptive pull request message", "weird/verbose/exoteric logic".
- AgenTag (arXiv 2608.00966, read through Pipeline Mag): "PR descriptions and commit messages provide nearly all of the attribution signal, whereas code diffs contribute little". https://pipelinemag.ai/posts/agentag-ai-pull-request-tells-prose-not-code/
- GitClear 2025: cloned lines up from 8.3% to 12.3% of changed lines; moved lines down from 25% to under 10%.
- arXiv 2411.04704: developers sorted ChatGPT code from human code at chance (50%).
- Unverified: Zig, Servo, Gentoo, NetBSD policies; code-level tells from secondary how-to posts.

## Anthropic
"a tendency to overengineer by creating extra files, adding unnecessary abstractions, or building in flexibility that wasn't requested"; "Only add comments where the logic isn't self-evident"; "Don't add error handling, fallbacks, or validation for scenarios that can't happen ... Only validate at system boundaries"; "Don't create helpers, utilities, or abstractions for one-time operations"; "Tests are there to verify correctness, not to define the solution"; clean up temporary files. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

## Classic sources
- Google review guide: "especially vigilant about over-engineering"; comments "mostly explain why instead of what"; keep consistency with existing code.
- Linux kernel style: "Functions should be short and sweet, and do just one thing"; "Comments are good, but there is also a danger of over-commenting"; descriptive globals, short locals. Patches: "Separate each logical change into a separate patch"; "imperative mood".
- Fowler: YAGNI; "smells don't always indicate a problem".
- Ousterhout: "Comments are crucially important"; Martin: "very hostile to gratuitous comments"; Clean Code: "Comments are always failures". https://github.com/johnousterhout/aposd-vs-clean-code

## Repo-level signs in terminal-pet
- Commits: 256 since 2026-10-02, 42 on one day; 17 of the last 20 carry a Co-Authored-By trailer; subjects median 70 characters, up to 700, describing the new state, some listing parameter values; 67 mention a round, candidate or judge.
- Trailers: no source asks to hide them; Ghostty and curl require disclosure. Stripping them to look human goes against every policy read.
- README.md: 5 headings, each with an emoji. AGENTS.md: 38,243 bytes, mostly judge-round history.
- `src/capybara_frames.rs` header names "(round 12)". `scripts/` holds 17 `capy_*` tools.

## Wanted text for the judge (Rust, no comments)
"Source code that a person reading this repository on GitHub would take as written and maintained by a careful programmer, with nothing in it that shows it was made with AI help. In every Rust file: the code carries no comments, by the owner's rule: names and structure say what the code does, a reason the code cannot show is kept outside the code, and a missing comment is not a fault; nothing is built for a case this program does not meet or a feature nobody asked for: no unused function, branch, parameter, switch, environment hook or option; a helper, wrapper or constant used in one place stays inline unless its name explains something the inline code cannot; no two functions do the same job, and no helper redoes or copies what another one already does; no failure is hidden: an error is not turned into a default, an empty value or silence (`let _ =`, `.ok()`, `unwrap_or`) where the caller or the user needs to tell it apart; no check or fallback guards a value the types or the code just above already guarantee, while checks on what the terminal, a file, a socket, the command line or the user hands in stay; no code is left from trial runs: probes, dump switches or debug output the program does not use; names are descriptive for items used across a file or module and short for locals, say what a thing is in today's code, follow one scheme across files, and carry no version, round, photo number or plan step; a tuned number is a named constant whose name says what it is; each function does one job and each file holds one subject, with related code together and in the order a reader needs it; new code follows the conventions already used elsewhere in the code. A fault is major when a person reading the file on GitHub would point to it as a sign the code was generated and not cleaned up. Following a line where it would make the code harder to follow is not a fault. Name the file and the line numbers and quote the line."

If comments are kept in some form, the first clause changes to: "comments are few and say only why, never what the code does or how it came to be".

Sources per clause: curl (opening); Anthropic and Fowler YAGNI (unused, one-use helpers, checks, trial code); GitClear (duplicates); kernel style (names, one job); Google (consistency); Fowler Code Smell (the not-a-fault line).

## Yardsticks for the judges
A hand-written reference (`ref-*`) catches judges that are too strict; a known-bad anchor (`wrong-head`: `src/capybara.rs` at a6f9ed0) proves they catch the obvious; a planted-fault anchor tests the level where the loop ends. A blind "person or generated?" question has no ground truth (people score 50%), so it is no pass criterion. Recommended: a fault list with file and line, the two anchors required, the reference as the strictness check. Python is not judged in this loop.

## Does removing every comment help
No source asks for zero comments; each names over-commenting or what-not-why comments as the sign. For removal: Clean Code, and AgenTag's finding that code style carries little signal. Against: Ousterhout; Anthropic's line assumes some remain. Zero comments removes today's signs but leaves about 17,000 lines of tuned numbers with no reason beside them, which can look stripped. Recommended by the research: sparse reason-only comments plus one `//!` line per module; "remove all" stays a valid choice of the owner's.
