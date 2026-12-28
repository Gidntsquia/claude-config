---
name: judge-loop-pilot
description: The pilot plan that comes before a judge-mode "## Judged loop" section, and how the user's words on the pilot and on each reference become its Rejected and Accepted lines. Only the planner reads this file, by path, when judge-loop-setup sends it here; nothing else loads it.
disable-model-invocation: true
---

# judge-loop-pilot

The loop's judges are held to what the user rejected or accepted, in the user's words. Before a first attempt exists nothing of this result has been judged, so a judge-mode plan is by default a pilot plan: it gets one attempt built for the user to react to, and the `## Judged loop` section is written on the replan that follows. The section's other lines and the time-limit question are in `~/.claude/skills/judge-loop-setup/SKILL.md`.

## The pilot plan

A judge-mode plan is a pilot plan until `plans/EVAL.md` holds the user's words on a pilot under `User said`:

- Its one requirement builds a first attempt into the pilot folder.
- Its `## Ask` says a judged loop follows the eval.
- It has no `## Judged loop` section, and the time-limit question waits for the replan.
- The pilot folder is `plans/pilot/` by default, because the loop's script owns `plans/loop/`; name another folder when the project already keeps its attempts in one.

Skip the pilot when the user's answers name a path they rejected or accepted, or say to skip it. Then write the section at once by steps 2 and 3 below, with one `Rejected:` or `Accepted:` line per named path in the user's words.

## The replan after the pilot's eval

1. Add a `Rejected:` or `Accepted:` line for the pilot folder, as the words under `User said` in `plans/EVAL.md` reject or accept the pilot, with those words copied, because every judge reads them.
2. When the section will list `References:`, label each path under it from words the user already gave (the first message, an answer, `User said` in `plans/EVAL.md`), and ask nothing about it, because a question that has the user judge a reference is a question on how the result is judged.
   - Words that accept a path add `Accepted: <path> | <those words>`, and words that reject it add `Rejected: <path> | <those words>`.
   - A path no words of the user cover gets no line, because a guessed label holds the judges to a choice the user did not make.
   - Every path stays under `References:`, labelled or not, because the judges compare the result with it either way.
3. Ask the time-limit question and write the section's lines, as `~/.claude/skills/judge-loop-setup/SKILL.md` describes.

## The lines

`Rejected: <path> | <words>` and `Accepted: <path> | <words>`, one per path, after the section's other lines. The words are the user's, copied, because a judge is shown them beside the path and a rewording is your judgement in place of theirs.
