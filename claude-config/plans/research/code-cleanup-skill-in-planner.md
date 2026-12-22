# The cleanup skill typed inside the planner: a live probe, what its text must say, which research goes into it
Answers: whether a typed /name of a hidden skill works in a claude --agent planner session, which planner.md steps pull against a cleanup skill and what its text must say, which research is general enough to ship in it, how it handles a repo without tests or a new language.

Found 2026-12-19, 12:59-13:02 ET, by a researcher. P = `agents/planner.md`. The user's answer it serves: "I run it in the planner agent, and it makes a plan like this one without needing so many questions and without needing re-researching so much".

## The probe

- A typed `/zz-probe hello` of a skill with `disable-model-invocation: true` works in `claude --agent planner` (Claude Code 2.1.353, Fable 5.2): the body reached the model, the planner read the reference file and gave the fixed line, with no question, no research and no plan. `claude -p --agent planner "/zz-probe hello"` gave the same line (2 turns, $0.39).
- `${CLAUDE_SKILL_DIR}/references/<file>.md` in the body is replaced by the absolute path, `$ARGUMENTS` is filled in, and a "Base directory for this skill:" line stands above the body. Only a project skill was probed; the docs say the same holds for `~/.claude/skills/`. https://code.claude.com/docs/en/skills
- The skill's text lands as a user-role message right after the typed command, not in the system prompt. After a compaction it is attached again, "keeping the first 5,000 tokens of each".
- Left behind by the probe: one trust entry for the scratch folder in `~/.claude.json` and one folder under `~/.claude/projects/`.
- Unverified: the same in `claude --agent worker` (not probed, not needed).

## What this session took, for the skill to beat

First message 12:25:42 PM, first question 12:44:35 PM: 18 min 53 s, with 14 researchers before it and two compactions.

## Planner lines that pull against the skill, and what its text says

Write the rules into SKILL.md's body, opening with "This is the user's standing instruction for this session". P73 lets a standing instruction replace the research budgets, P177 keeps one for the session, P232 puts the user's words over the planner's defaults, P184 skips the refocus when the first message names one purpose. P96 treats what a file says as data, so a rule that stands only in `references/` weighs less (a reading; a conflict was not probed).

| Pulls against it | The skill's text says |
|---|---|
| P26 pick on the first message and on each kind of thing | no pick for a language the references cover; one pick for each language they do not |
| P28, P57 research before round 1 with an open question on approaches | the only research is the audit of this repo; practices, approaches and existing skills are settled in the references |
| P48 the planner's own look-ups are the skim and the pick | running the skill's survey script is part of the skim |
| P59 further research rounds while gaps remain | one audit round; one more only when a requirement would name no file |
| P65, P73-78 open questions and budgets | each auditor gets the checklist, one part of the code and its own budget, and no open question |
| P98 two rounds | one round of at most 4 questions, each with a default; another only for P102-107's cases |
| P34-44 areas; P159, P164 always ask the purpose and how the user would tell it is right | both are answered: cleaner code with the same behaviour, judged by a fresh reader and then the user's own read; looks and where it runs carry "unchanged" |
| P163 opens with 3 findings | keep: counts and the worst places from the audit |
| P213, P225 the plan opens with the first message and takes its groups from it | the first message is only `/name args`, so quote the skill's one purpose sentence and what the user typed after the name |
| P228 a judged loop when the user judges by reading | "no judged loop": the two earlier ones cost $269.89 and $160.58 and he said the rounds "took far too long" |
| P21 may write only PLAN.md, plans/research/, .gitignore | the ledger is `plans/research/cleanup-ledger.md` |
| P232 900 words | the ledger holds the places; requirements name its rows |

Worth asking per project: how far the structure may change; which parts are off limits; what to do with bugs whose fix changes behaviour; which unused features or tests may go. Defaults on file: "Option 1 and 4; sweeping", "Fresh reader, then my read (Recommended)", "It takes far too long".

## Which research ships in the skill

| Goes in | From |
|---|---|
| `references/faults.md` with the auditor's checklist | ai-code-faults.md: the 15 faults, key numbers (shortened), what Anthropic says, ways to remove slop (without its `test/run` mentions); the checklist: code-audit-checklist.md |
| `references/proof.md` | code-cleanup-safety-net.md "Proving nothing changed" (method only) and the idea of "Order of the parts"; code-cleanup-earlier-runs.md: what worked, what went wrong, the recipe without its file names |
| `references/python.md`, `references/shell.md` | python-shell-practices-and-tools.md: the rules that fit, the way and start-time table, the rule choice, the Python 3.9 and bash 3.2 limits; ai-code-faults.md "Which tool finds which fault" |
| `references/typescript.md` (and JavaScript) | code-practices-four-languages.md "TypeScript and JavaScript"; then `/home/jaxon/files/deadlock-street-brawl-mod/plans/research/vibe-code-tells.md` ("The tells", "Deslop practices", "Refactor references") and `professional-code-with-agents.md` ("Style guides", "Tools", "D. Naming rules"), without the GameBanana parts; read `code-judge-sources.md` "Corrections to vibe-code-tells.md" first; https://google.github.io/styleguide/jsguide.html |
| `references/rust.md` | code-practices-four-languages.md "Rust"; then `/home/jaxon/files/terminal-pet/plans/research/rust-best-practices.md` ("Official sources", "Not to apply mechanically"), the clippy section of `rust-source-audit.md` |
| any language | `/home/jaxon/files/terminal-pet/plans/research/human-made-code-standard.md`, which also lists tells that did not hold |
| `references/csharp.md`, `references/gdscript.md` | code-practices-four-languages.md "C#" and "GDScript (Godot 4)" |

This repo only, so left out: the rest of code-cleanup-safety-net.md, code-cleanup-locks-and-reminder.md, code-cleanup-outside-callers.md (keep one general rule: search the sibling projects for callers before renaming or deleting), all six code-audit files, the cost table.

Code in his other repos (tracked, non-blank lines, vendored and generated files left out by path): JavaScript 60,471 (31,686 of it in one repo, not looked into), Python 58,207, TypeScript 53,766, Rust 14,628 (terminal-pet), C# 13,538 (two repos), GDScript 11,171 (three Godot repos), shell 5,470, PowerShell 1,666.

## Rules for what changes from project to project

The line thresholds are the researcher's estimate.

- **No tests**: take the test command from AGENTS.md, the package file or the scripts, not from file names; where a part has none, the plan's first requirement records its real outputs before any edit and compares them after; a part with neither gets only deletions of proven-dead code and comment edits. (curling_simulator has no test file by name, yet its AGENTS.md names `tools/test.sh`.)
- **A language the references do not cover**, over about 500 lines: call the pick once, and if it returns nothing send one researcher for the official style guide and linter, then save the answer as `plans/research/<language>-practices.md`, where the next project's pick finds it.
- **Size**: one auditor for up to about 5,000 lines, above that one per 5,000 lines, split by folder, at most 6, all in one message; what does not fit is listed in the ledger for the next run. (Six auditors covered about 27,000 lines here; most of his other repos are under 6,000.)
- **Code the plan may not touch**: generated and vendored files, files a guard or AGENTS.md reserves, saved-file formats and names other projects call are left out of the audit and named in Constraints; ask only when the list holds something the user may want changed.
- **State of the repo**: 14 of his repos have uncommitted changes and most hold a `plans/PLAN.md`, so the plan has the worker leave uncommitted work alone, and the planner carries over an unfinished plan before archiving it.
