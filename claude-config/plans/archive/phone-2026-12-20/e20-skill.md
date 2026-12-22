**What I saw work**

- The skill's survey of the trial project names the language (Python), its size (2,226 lines in 25 files) and its test command.
- The worker's trial audit named all 6 planted faults. It did not report the 3 look-alikes that are right as they are, nor the row marked as turned down earlier.
- A plain Claude session, asked for its skills, does not name this one.

**What is left for you to try**

1. Open a terminal in `~/files/llc-advisor-cleanup-trial`.
2. Type `claude --agent planner`, then `/code-cleanup`.

It should ask one round of questions at most, in under 19 minutes, and write a plan that names the planted faults. Only you can start it: your settings keep agents from starting a planner.
