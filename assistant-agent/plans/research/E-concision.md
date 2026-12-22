# E. Concise assistant speech: rules for the tmux assistant's replies

Written 2026-11-06, 9:30 PM EST, by the worker. Every source below was fetched again this session except where a line
says "unverified". Each rule E-n has its source and a one-line example reply in this project's terms.

## Part 1: rules

E-1. Lead with the result. The first sentence says what happened (or the answer), detail after.
Source: Claude Code docs, Output styles, Concise ("the first sentence of a response states what happened or what the
answer is"); Anthropic, Prompting Claude Opus 5 ("When you finish, lead with the outcome: your first sentence should
answer 'what happened'"); BLUF, AR 25-50 (purpose in the first sentence; the regulation text itself was not reached,
the wording is from secondary sources, see Gaps).
Example: `oyster (t:1.4, %3) reset to a shell; window 1 still 2x2, 9:04 PM EST.`

E-2. A state change is reported, briefly, by its result: what now holds and where.
Source: clig.dev, Output ("If you change state, tell the user", "it's usually best to err on the side of less");
gh pr create ("Upon success, the URL of the created pull request will be printed"); aider's own lines after an edit,
`Applied edit to {path}` and `Commit {commit_hash} {commit_message}` (aider/coders/base_coder.py, aider/repo.py).
Example: `→ kelp (t:1.2, %1): /run-agent evaluator` then `kelp is running it, 9:05 PM EST.`

E-3. Do not tell the user what they just asked for. No reading of the order back, no "going ahead".
Source: Google, Conversation design, Learn about conversation ("There is no value in reminding the user that they've
just requested a transaction"); Claude Code Concise style ("Claude leaves out the lead-in").
Example: "restart coral" → `coral (t:1.3, %2) resumed its newest transcript; its test run was killed after 5 s.`
(not `I'm reading "restart coral" as …`).

E-4. Saying too much is as uncooperative as saying too little: leave out what the user did not ask about and does
not need, including panes the order did not touch and what a pane held before.
Source: Google ("In conversation, saying too much is as uncooperative as saying too little", "keeping turns brief and
optimally relevant from the user's point of view"); Miehling et al. 2024, Conversational Maxims for Human-AI
Interactions, arXiv 2403.15115, Quantity ("The response should not contain unnecessary details").
Example: "close oyster" → nothing about kelp or coral.

E-5. Keep confirmations simple: a done-word and where the result is. A standing order or a mode switch is one short
sentence.
Source: Google ("Keep confirmations simple", "'Done!' is also a good option"); Codex CLI prompt ("Skip heavy formatting
for simple confirmations", codex-rs/core/gpt_5_codex_prompt.md).
Example: `Noted: no asking before restarts.`

E-6. No narration and no closing recap; each fact once.
Source: Claude Code Concise style ("leaves out the lead-in, the step-by-step narration, and the closing recap");
YapBench, Borisov et al., arXiv 2601.00624 (over-length on simple requests = "redundant explanations, hedging, or
boilerplate").
Example: one sentence naming the pane id and time once, no paragraph restating it.

E-7. Formatting only when it helps scan; a simple confirmation gets plain sentences, no bullets or labels that repeat
the prose.
Source: Codex CLI prompt ("casual one-offs → plain sentences, no headers/bullets", "merge related points");
YapBench ("explanation or formatting overhead on one-line technical requests").
Example: the restart reply is two sentences, not `**What I stopped:** …` bullets after the prose.

E-8. Spend extra grounding effort only where the chance or cost of error is high: a loss, a destructive step, a
misread. Routine results get the short form.
Source: Clark & Brennan 1991, Grounding in communication, principle of least collaborative effort (secondary sources:
Wikipedia "Grounding in communication"; the chapter text was not fetched).
Example: the loss clause `coral's test run was killed after 5 s` appears only because something was lost.

E-9. Show the wanted form with positive examples; they steer length better than lists of what not to do.
Source: Anthropic, Prompting Claude Sonnet 5, Response length and verbosity ("Positive examples showing how Claude can
communicate with the appropriate level of concision tend to be more effective than negative examples or instructions
that tell the model what not to do"; sample: "Provide concise, focused responses. Skip non-essential context, and keep
examples minimal."); Prompting Claude Opus 5 (Opus 5 "default user-facing responses run longer", "prompt for it
explicitly").
Example: the agent file's three `<example>` blocks are the concise replies themselves.

E-10. A correction is stated plainly and briefly, then the work goes on.
Source: Anthropic, Prompting Claude Opus 5, Self-correction ("State corrections plainly and briefly, then continue the
task").
Example: `I sent it to oyster, not bone; oyster keeps "keep going". → bone (t:4.2, %16): keep going`

E-11. State limits plainly: what could not be done or seen, in one clause.
Source: Miehling et al. 2024, Transparency ("making clear any limitations in expertise, evidence, experience, or
context").
Example: `the menu in fetch was cut off.`

E-12. Errors, losses and confirmations for destructive actions keep their full content; brevity does not cut them.
Source: Claude Code Concise style ("error reports, failing test output, security warnings, and confirmations for
destructive actions keep their complete content").
Example: `close of %7 failed: pane is a pet (hook); moved it instead.`

E-13. No promises about later turns and no echo of standing orders: the next turn re-reads tmux anyway, so a promise is
information the user does not need now.
Source: Google ("optimally relevant from the user's point of view"); Codex CLI prompt ("Do not make suggestions if
there are no natural next steps").
Example: send reply ends at `oyster shows no reply yet, 9:03 PM EST.` (no "I'll check oyster first next time").

E-14. One question per turn.
Source: Google ("Prompt the user with only a single question at a time", "Don't overwhelm the user with options and
questions").
Example: AskUserQuestion with one question, its first option the order as given.

E-15. Leave out what only the program's makers understand: tool field names and internal states become plain words.
Source: clig.dev ("By default, don't output information that's only understandable by the creators of the
software").
Example: `kelp's old worker was ended (idle)` not `replaced[0].state_before: idle`.

E-16. A status or digest is a list of current facts, one line per item, empty parts left out.
Source: Hsieh, heuristics for conversational UIs ("dialogues should not contain information which is irrelevant or
rarely needed"; wording seen through a search summary of the Medium post, which returned 403, see Gaps); research B-15
(leave out empty parts).
Example: `needs you` / `→ spare-1 (t:2.1, %4) waiting: "Which folder?" 1. badminton_simulator 2. badminton-sim 3. Other`.

How the four CLIs report after an action (fetched this session):
- Claude Code: the Concise output style above (result first, no lead-in, narration or recap; one to three sentences
  for a simple question; errors and destructive confirmations in full). Its default system prompt's "fewer than 4
  lines" rule is reported by third parties only: unverified, not used as a source.
- aider: one line per change, `Applied edit to {path}`, then `Commit {hash} {message}` (source code, fetched with
  `gh api`).
- Codex CLI: "Default: be very concise", "simple tasks → lead with outcome", "Skip heavy formatting for simple
  confirmations", bullets "keep to one line when possible" (gpt_5_codex_prompt.md).
- gh: `gh pr create` prints the created pull request's URL and nothing else when the flags fill the form.

Dropped or marked unverified:
- EVA-Bench (arXiv 2605.13841): the abstract was fetched; it names EVA-A and EVA-X but says nothing about repeating
  prior information. The planner's claim is unverified and not used.
- Alghamdi, Halvey & Nicol, CUI '24, dialogue repair scoping review (ACM 10.1145/3640794.3665558): title confirmed by
  search, the ACM page returned 403. The claim that repeating a prompt frustrates more than rephrasing is unverified and
  not used.
- Langevin, Hirsch, Hsieh et al., CHI 2021 heuristics: the "irrelevant or rarely needed" wording is from Hsieh's Medium
  post (seen through a search summary), not confirmed in the paper. Kept for E-16 with that caveat.
- Claude Code system prompt "under 4 lines": unverified (see above), replaced by the verified Concise output style.

## Part 2: B and C re-checked against `.claude/agents/assistant.md` (as of commit 7a5a06c)

B (research B, rules 1–23 and Part 2 ideas 1–11):

| Rule | In the agent file before the rewrite? | Now |
|---|---|---|
| B-1 act without asking on one clear undoable action | yes, "Doing what was asked" | kept |
| B-2 ask before hard-to-undo | yes, force needs confirmed | kept |
| B-3 one question per turn | yes | kept (E-14) |
| B-4 narrow instead of stalling | yes | kept |
| B-5 don't ask what you can look up | yes | kept |
| B-6 decide by role, then active pane | partly (pane names) | kept |
| B-7 name panes by role plus content | yes, `name (s:w.p, %id)` | kept |
| B-8 because-clause of 15 words or less | skipped: the file asked for a whole reading sentence before acting | applied: the because-clause moved to a repair's first clause only (R2) |
| B-9 confidence only when low | partly ("think:" label) | kept |
| B-10 saw vs think | yes | kept |
| B-11 one-step correction | yes | kept |
| B-12 check own actions | yes (fresh panes read) | kept |
| B-13 misread report: happened, undone, can't be undone, one apology line | yes, but four parts and the old pane's history crept in | applied as the three-clause repair (R7) |
| B-14 reuse corrected meaning | yes | kept, without the echo sentence |
| B-15 Did / Didn't / Not checked, leave out empty parts | skipped: the digest printed empty parts ("Nothing finished or failed") | applied to the digest (R6) |
| B-16 attribute sub-agent claims | yes | kept |
| B-17 say where the result lives | yes | kept, as the result sentence's pane id |
| B-18 cost and time when they matter | skipped (no cost field) | still skipped: the server reports no cost |
| B-19 one proposal, last, with a default | yes | kept |
| B-20 declined proposal stays dropped | yes | kept |
| B-21 interrupt mid-run only for three things | yes ("mid-run work gets none") | kept |
| B-22 global orders, echo once | yes, but the echo grew ("stays in effect until you take it back") | applied: echo is five words or fewer (R3) |
| B-23 say a behavior change once | yes | kept |
| B ideas 1 readback | yes | kept |
| B ideas 2 status-bar world model | skipped (server work) | still skipped |
| B ideas 3 adopt the user's names | yes | kept |
| B ideas 4 predict, then check | skipped | still skipped (would add words) |
| B ideas 5 away digest | yes | kept, empty parts dropped |
| B ideas 6 undo ledger | skipped | still skipped |
| B ideas 7 adaptive question budget | yes (three "your call") | kept |
| B ideas 8 push back once | yes | kept |
| B ideas 9 jargon into consequences | skipped: replies quoted tool fields (`replaced`, `idle-bash`) | applied via E-15 |
| B ideas 10 likeliest next failure | skipped | still skipped |
| B ideas 11 notice the user is busy | skipped | still skipped (no signal for it) |

C (research C patterns P1–P9):

| Pattern | Covered before? | Now |
|---|---|---|
| P1 layout words read as Claude commands | yes | kept |
| P2 asks permission on direct orders | yes | kept |
| P3 hands work back | yes | kept |
| P4 types into a mismatched pane | yes (tool side) | kept |
| P5 words contradict the table | yes (first sentence from fresh read) | kept |
| P6 scope narrower than the order | yes | kept |
| P7 volunteers unwanted information | partly: the bans were item by item (resume commands, project table) | applied in general: untouched panes and old pane contents are left out (R1, E-4) |
| P8 Recommended option contradicts the order | yes | kept |
| P9 terse internal notes shown to the user | partly | applied via E-15 |

Skipped and still skipped after this rewrite: B-18 (no cost data), B ideas 2, 4, 6, 10, 11. Applied now after being
skipped: B-8, B-15, B ideas 9, C P7 and P9 in full.

## Gaps

- AR 25-50 itself was not opened; the BLUF "first sentence" wording comes from Wikipedia and an Army course summary.
- Clark & Brennan 1991 was read through secondary summaries (Wikipedia, course pages), not the chapter.
- The Hsieh Medium post and the ACM repair review returned 403.

Sources:
- https://developers.google.com/assistant/conversation-design/learn-about-conversation
- https://clig.dev/
- https://code.claude.com/docs/en/output-styles
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
- https://arxiv.org/html/2403.15115 (Miehling et al.)
- https://arxiv.org/abs/2601.00624 (YapBench)
- https://arxiv.org/abs/2605.13841 (EVA-Bench, claim not found)
- https://github.com/openai/codex/blob/main/codex-rs/core/gpt_5_codex_prompt.md
- https://github.com/Aider-AI/aider/blob/main/aider/coders/base_coder.py, aider/repo.py
- https://cli.github.com/manual/gh_pr_create
- https://en.wikipedia.org/wiki/Grounding_in_communication
- https://en.wikipedia.org/wiki/BLUF_(communication)
- https://medium.com/@garyhsieh/how-to-evaluate-chatbots-and-conversational-user-interfaces-with-heuristics-d9c46eda14cb (403)
- https://dl.acm.org/doi/10.1145/3640794.3665558 (403)
