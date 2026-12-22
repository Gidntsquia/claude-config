# Prompt refinement: what the patched planner.md still breaks, and how Anthropic words such lines

Answers: finish-the-task line wording, negative phrases in agent files, wall-of-text paragraphs, fixed numbers without reasons, scripted strings, style rules that break each other.

Researched 2026-12-11, 3:48 to 3:56 PM ET, by four researchers. Paths are under `patches/files/` unless they start with `trial/`.

## The finish line ("and not before")

- The sentence "The model is more likely to stop early at lower effort levels" is on the fable-5-2 page, section "Calibrate effort", not on the opus-5-5 page that rule 15 cites: "For agentic work at `low` or `medium`, add the text in Finish the whole task. The model is more likely to stop early at lower effort levels."
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2#finish-the-whole-task
- That page's "Finishing work" example: "Please avoid stopping while you still owe work the user asked for. Be persistent and do not stop unless needed."; "carry on with work that does not depend on the user's answer"; "Stopping before the task is complete is very rarely merited, as in when the task can't move forward without user input, or where the blocker is deliberate".
- opus-5-5, "Unattended agentic runs": the model "is responsive to instructions that name the specific kinds of early stop you want it to avoid"; "it also helps to name the stops you do want".
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5#unattended-agentic-runs
- best-practices, "Managing context limits": "do not stop tasks early due to token budget concerns… Never artificially stop any task early regardless of the context remaining."
- All three examples hold negations. What "and not before" lacks is the end condition and the allowed stops.
- Ranking of the four ways: reword rule 15 and step 6 > move the line to the opening > reword step 6 only > drop the line (dropping goes against "add the text in Finish the whole task" at low effort).
- Suggested rule 15: "At low or medium effort, name the last step and keep going until it is done; name the early stops to avoid and the ones that are allowed (the user must answer, or a deliberate blocker)".
- Suggested step 6 ending: "keep working until the hand-off lines are written, and stop earlier only to wait on an AskUserQuestion answer."

## Negative wording: which rewrite the evidence supports

- Ranking: positive where it reads as well > bare prohibitions only > zero negatives.
- "Tell Claude what to do instead of what not to do" stands under "Control the format of responses" on the best-practices page.
- Same page, "Formatting preferences": "NEVER use ellipses" is marked less effective; "Your response will be read aloud by a text-to-speech engine, so never use ellipses since the text-to-speech engine will not know how to pronounce them" is marked more effective. The reasoned prohibition is kept.
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Anthropic's sample prompts there keep scoped negatives: "Never speculate about code you have not opened"; "Do not copy full account numbers ... unless the task needs them in full", followed by "Use the last four digits where a reference is enough".
- Skills page, low-freedom example: "Do not modify the command or add additional flags."; strictness is tied to fragility.
  https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- fable-5-2: "The model treats an instruction that contains 'never' as absolute"; rewrite "absolute rules with their scope and reason".
- Outside Anthropic: Jang, Ye and Seo (2022) report weaker results on negated prompts for OPT and GPT-3 models; old models, no Claude. https://arxiv.org/abs/2209.12711
- Test for one phrase: keep the negative only if its positive restatement would lose the limit, and then say in the same sentence where it applies and why.
- Not checked: the sonnet-5 page, code.claude.com memory and best-practices pages, the published claude.ai system prompts, arXiv 2306.08189's numbers.

## Negative phrases by file

- `agents/planner.md`, 29 phrases on 21 lines: L22 "do them without asking"; L31 "and not before"; L48 "runs only when", "carries only that fact"; L52 "you read only their notes", "not only a probe", "Only what is on the list is looked up"; L63 "or the plan leaves it out", "Only an input the build itself produces"; L65 "only the user's own messages… change"; L71 "there is no cap"; L72 "earns no question", "carries only the open items, never a value, label…"; L74 "asks only whether", "Write no plan while", "there is no such note"; L77 "Only the ledger keeps"; L83 "and not just the label"; L93 "not from your guess"; L97 "asks only what it left open", "asked again only when"; L98 "only the few… become full requirements"; L102 "never asked a third time the same way", "No trigger, no question"; L110 "without the option descriptions", "never the chain of earlier answers", "leaves no '(superseded…)' or 'dropped' note, and neither word appears anywhere"; L111 "only what the worker cannot find", "no quote lists, pasted command output or page text"; L113 "never a group, unless"; L116 "not the behavior again"; L146 "start the worker only when".
- `agents/researcher.md`, 7 phrases: L15 "and only those", "return to it only when"; L18 "and not before"; L23 "the repo's scripts stay unrun, nothing is installed, no file is written"; L24 "leaving it only to read"; L32 "stays the only thing you act on".
- `planner-mcp/server.py` and `planner-mcp/catalog.py`: none as instructions.

## Paragraphs and sentences over 80 words

- planner.md paragraphs: L19–22 (81), L26–31 (171), L35–40 (83), L44 (110), L46–48 (108), L50–56 (182), L58–61 (172), L63 (222), L71–72 (175), L74–75 (170), L77 (141), L79–85 (140), L93 (180), L95–98 (187), L102 (160), L110–117 (585).
- planner.md sentences: L50–52 "First write the fact list…" (102), L58 "From the researcher's reply…" (87), L58–61 "A settled line…" (85), L74 "An answer typed…" (83), L110–116 (521, one sentence).
- researcher.md paragraphs: L13–19 (206), L26–32 (141); no sentence over 80.
- Anthropic on form: "Provide instructions as sequential steps using numbered lists or bullet points when the order or completeness of steps matters"; "XML tags help Claude parse complex prompts unambiguously" (best-practices page).
- Sections that can become lists with the same behaviour: Areas (the 7 areas), Research (timing, fact list and tiers, reply handling), Rounds (the kind (a)–(c) triggers plus short rules), Refocus (triggers; the question in `<example>`), PLAN.md (one bullet per heading). Hand-off is already short.

## Fixed numbers and whether the value has a reason

- planner.md, reason in the sentence: L44 "at most three groups"; L84 "at most 4 options"; L98 "(at most 5)"; L116 "at most 900 words", "a requirement at most 40".
- planner.md, no reason or a partial one (14): L52 "at most 3 open questions"; L53–55 the three tier budgets and "+6 calls and 5 minutes"; L58 "at most 25 words" (partial); L66 "at most 2 questions"; L71 "4 questions per round"; L71 "Two rounds is the norm"; L93 "at most 3 findings, one sentence each" (partial); L102 "more than half", "2 or more rounds"; L111 "3–5 numbered checks"; L111 "at most 8 bullets".
- researcher.md, no reason (6): L13 "at most 3 questions"; L13–14 the three budgets; L17 "+6 calls and 5 minutes"; L22 `--max-time 10`; L23 `timeout 30`; L29 "at most 60 words".
- AskUserQuestion's schema allows 1–4 questions per call and 2–4 options per question (tool definition in the planner session, 3:40 PM ET).
- Anthropic: a hard limit such as "one instruction per sentence, in 20 words or fewer" can make prose choppy (fable-5-2 page).

## Scripted strings and who reads them

- Read by nothing else in claude-config at `c8507d8` (agents, skills, test, local-tools): the L102 refocus question and its four labels; L74 "Plan written; N open items under Ask"; L74/L110 "Open: <item> — planner's default: <x>"; L98/L131 "also, built after the above: …"; L60 "both outcomes built: requirement <n>"; L59/L111 "Unverified:"; L113 "Parts from:"; L63/L72 "(assumed)"; L72 "Round 3: your round-2 answer…".
- Read by something: L52 "read these first" (researcher.md L15); L58 "Answers: " (`planner-mcp/catalog.py` L116, regex `^Answers:\s+`); L29 "`researcher` subagent" (bats L213, L222); L13 "/../planner-mcp/server.py" (bats L184); L140/L144 the run-agent.sh commands (bats L82, L148).
- Not checked: whether worker.md or evaluator.md read the PLAN.md headings.
- Anthropic gives no direct rule on word-for-word strings; the skills page ties strictness to fragility.

## Style rules that break another rule

- Rule 15 "and not before": rules 1 and 16. Rules 22, 33, 41, 20 (titles), 11 "with no say-once rules", 24 "may not touch", 17 "is not one": rule 1. Rule 17 also lacks a reason clause (rule 4). Rule 12 "(7.37095.0, November 2026)": rule 33. Rules 2, 3, 5, 6: no reason clause (rule 4).

## The pick tool's strings (server.py, catalog.py)

- No model-facing paragraph or sentence over 80 words: PICK_DESCRIPTION (server.py L27–39) is about 200 words in four paragraphs; PICK_ASK (catalog.py L73–77) and NOTE_ASK (L78–84) are shorter.
- Every number in the strings has a reason comment on its constant (PICKS 10, SEEDS 3, LIMIT_S 120, NOTE_WORDS 25, NOTE_BATCH 10; catalog.py L44–66), except the 200-character cut on the reason quoted in the no-pick sentence (catalog.py L240, L244).
- Formats and readers: PICK_ASK's paths are read by `answer_paths` (L274–281); NOTE_ASK's "number, tab, note" by `parse_notes` (L369); the tool's "absolute path, tab, note" lines by planner.md L52 and L93; "No pick was made: " by planner.md L93; the bracketed last line (built at L347) by nothing.
- Rules broken outright: none. Weak spots: rule 26 (the 200-character cut), rules 20 and 39 (the description promises a bracketed last line no agent file uses).

## Text the tests and scripts pin

- `test/quick/agent-prompts.bats`: L184–185 the server path equals "/../planner-mcp/server.py"; L190 tools line holds `mcp__research-catalog__*`; L213, L222 '`researcher` subagent' in planner.md; L215 researcher.md name; L223 tools `^Agent(\(.*researcher.*\))?$`; generic checks L43, L71, L82, L148, L161–169.
- `trial/write_agent_practices_results.py`: 77 PLANNER and 27 RESEARCHER rows, each kept row's `find` string must be in the new file (examples: "at most 3 findings", "at most 8 bullets", "are routine: do them without asking", "at most 60 words"); L267 needs "catalog.py", "exit 3", "10 files", "1½", "skills/research-catalog" absent.
- `trial/planner_file_shots.sh` L9–16 finds its four ranges by text: the frontmatter; '^2\. Call `mcp__research-catalog__pick`' plus a line each side; '^4\. Research through the `researcher` subagent'; '^When research ran before round 1'.
