```
idea  >  planner  >  PLAN.md  >  worker  >  app + WORKER_NOTES.md  >  evaluator  >  EVAL.md  >  ship 🎉
             verdict replan: back to the planner      verdict rerun worker: back to the worker

claude --agent planner "<your idea>"                    menu questions, writes plans/PLAN.md
claude --agent worker "."                               builds the app, writes plans/WORKER_NOTES.md
claude --agent evaluator "."                            windows beside its questions, writes plans/EVAL.md
claude --agent evaluator "phone"                        the same eval as pictures in the chat
claude --agent worker "."                               when EVAL.md says: rerun worker
claude --agent planner "Replan based on plans/EVAL.md"  when EVAL.md says: replan
claude --agent assistant                                runs your tmux sessions: status, launch, send, close, retile

/run-agent worker "."                                   replace this tmux pane's session with the worker
/run-agent worker "." in 2h                             the same at a time (at 9pm, tomorrow at 1am, after window)
/run-agent evaluator "." confirm                        ask before replacing the pane
/run-agent worker "." window                            open it in a new tmux window instead
/run-agent planner "a" + planner "b"                    several runs side by side in one new window
run-agent jobs | run-agent cancel | run-agent clean     list scheduled runs, drop one, delete old job files
guard status | guard allow 2h | guard usage             usage-guard: today's count, lift the limit for 2h, token use
```
In your project folder. In tmux, the `/run-agent` line an agent ends with is the handoff: it replaces the session, so you skip `/exit`. Elsewhere, `/exit` leaves an agent and you type the next `claude --agent` line. **`/compact`** = same task, shorter memory; **`/clear`** = new task.

- [ ] Windows only: WSL installed, Terminal opens an Ubuntu tab ([Setting Up WSL](Setting-Up-WSL))
- [ ] Terminal open; `claude --version` prints a version (else [install it](https://code.claude.com/docs/en/setup))
- [ ] `claude` once: pick **Claude account with subscription**, sign in in the browser, `/exit`
- [ ] `git clone https://github.com/Gidntsquia/claude-config && cd claude-config && ./install.sh`
- [ ] `claude --agent helper` (in a second terminal when stuck) shows its menu; [full setup page](Setting-Up-Claude-Code)

**Pitfalls:** **1.** An hour away without `/compact`: cold cache, full price. **2.** One giant session: start fresh per task. **3.** Vague planner answers: pick the recommended option. **4.** Don't hand-fix between runs; tell the worker. **5.** Permission prompts are normal.
Next: [Getting Started](Getting-Started), the loop with pictures.
