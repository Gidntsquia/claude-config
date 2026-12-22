# restore-sessions: how the code works today and where a user feels its faults

Answers: the steps of a restore and their scripts; how sessions are found, chosen, placed and resumed; every way the check prints a false FAIL; which permissions it has; what its tests cover; how to check a resumed session without reading pane text.

Researched 2026-12-20, 1:23 PM ET, on main (4238bb8). Paths are under `skills/restore-sessions/` unless they start elsewhere.

## Steps (SKILL.md)

Work folder `D=~/.cache/restore-sessions/<stamp>` (SKILL.md:10-11).

1. `stop-time.sh ["<time>"]` prints `stop`, `boot`, `prev` lines; exit 1 with `no stop time: …` makes the model ask (SKILL.md:28-37; stop-time.sh:17-40).
2. `find-sessions.sh "<STOP>" [--since "<PREV>"] > $D/candidates.tsv`, 13 tab-separated columns: id cwd agent model mode midtask written transcript why name entrypoint first_command replies (candidate.py:9-22).
3. `plan.sh --candidates … --out "$D" --stop … [--boot … --prev …] [--fix …]*` writes plan.tsv, skipped.tsv, ops.tsv, before.txt and prints a 7-column table and a skipped list; exit 3 means a correction was not applied (plan.py:121-151).
4. One AskUserQuestion: Yes / Change something / No; each correction is a `--fix` and step 3 reruns (SKILL.md:60-75).
5. `apply.sh "$D"` writes actions.log, panes-final.tsv, wt.tsv, sent-<pane>.txt; prints `applied N steps`, `window: …`, `WARNING: …`; exits 1 on any warning (apply.sh:337-357).
6. `verify.sh "$D"` writes report.md and capture-*.txt; the model then Reads a screenshot (SKILL.md:87-96).
7. The model pastes report.md word for word (SKILL.md:98-106).

## Finding and choosing

- Read: `~/.claude/projects/*/*.jsonl` (find_sessions.py:53-57) and `~/.claude/sessions/<pid>.json` (find_sessions.py:70-84).
- "recent": transcript mtime in [stop − 60 min, stop + 5 s] (find_sessions.py:27, 92). "open at stop": the process file was written in [since, stop + 5 s], kind interactive, pid+procStart not alive (find_sessions.py:60-67, 81-84); `since` is PREV, else stop − 24 h (find_sessions.py:113).
- The process-file check is off when a projects dir or RS_PROJECTS is given without RS_SESSIONS (find_sessions.py:100-105).
- Never listed: last prompt was /exit or /quit (transcript.py:26-27, 70-73).
- Refused by the plan: "already running" (`pgrep -af claude` shows the id, or the transcript was written after BOOT); "cwd no longer exists" (choose_sessions.py:34-61).
- Set aside unless `keep`: an entrypoint not starting with `cli`, a first command of `/restore-sessions`, 0 replies, a path part matching `plans|experiments|evals?|eval_.*` (choose_sessions.py:13, 64-74).
- Only the newest session per git top-level is kept (choose_sessions.py:77-102).
- "ended earlier": the newest per project written in [prev, stop − 60 min) (choose_sessions.py:123-134).
- No count cap.

## Reopening and placing

- Keys typed into a shell pane: `cd '<first cwd>' && claude --resume <id> --model <transcript's last model id>` + Enter (apply.sh:205, 87-90). No `--agent`, no `--permission-mode`.
- Target tmux sessions "0", then "1" (layout.py:11). Top-left of each window gets a pet: an existing pet is swapped there, else an idle top-left shell takes one, else a split (layout.py:124-137).
- Any idle shell in a window of 0 or 1 is reused, else a new split while the window has under 4 panes (layout.py:139-145, 187-195); overflow goes to a new window in session 1 (layout.py:195). Layout is `select-layout tiled` (apply.sh:71, 143, 159).
- Candidates are placed oldest first (find_sessions.py:97). The pane recorded in the process file's `tmux` field is not used.
- New tmux sessions are `-x 200 -y 50` in $HOME (apply.sh:99). A Windows Terminal window opens per new session, plus a grouped view `<S>-<W>` for a filled window no client shows (apply.sh:252-307).
- The session running the skill is set aside (choose_sessions.py:67) and its pane counts as busy (layout.py:83).

## The check, and its false FAILs

- Sleeps a fixed 12 s (verify_report.py:25, 126), then `capture-pane -p -J -S -300` with no `-e`, so dim text reads as typed text (captured_pane.py:35).
- Lines: `- PASS <S:W.P> claude <id8>: prompt shown; agent X; mode Y; model Z` or `- FAIL <target> claude <id8>: <problems joined by "; ">`, then `    > <evidence>` lines (verify_report.py:100-106; resumed_pane.py:100).
- A session that came back still prints FAIL when:
  - (a) anything follows `❯` on the prompt row: "input box is not empty" (resumed_pane.py:89). A grey suggestion defeats this.
  - (b) `No conversation found|Session not found|not found.*session` appears anywhere in 300 scrollback lines, conversation text included (resumed_pane.py:16, 57).
  - (c) "trust this folder" appears in the last 25 lines (resumed_pane.py:59).
  - (d) the `claude --resume` line is not exactly once and last on the shell screen (resumed_pane.py:44-53), as in a reused pane with an older resume line.
  - (e) the last line starting with `❯` is a menu cursor (`❯ 1. …`) (resumed_pane.py:63-65).
  - (f) a large transcript is not drawn within 12 s: "no Claude prompt" (resumed_pane.py:114-115); no retry.
  - (g) the label, mode or model differs from the transcript (resumed_pane.py:91-98). Plan mode is not passed on resume, so a session saved in plan mode likely FAILs (inferred, not run).

## Checking without pane text

- `~/.claude/sessions/<pid>.json` holds `sessionId`, `cwd`, `agent`, `name`, `tmux` (the pane id) and `status` (idle, busy, waiting, shell seen across 154 files). find_sessions.py:70-84 already parses these files.
- `claude agents --json` has the same without the pane, at one node start per call.
- The pane's command or process tree shows started, not idle; a resume may write nothing to the transcript; `capture-pane -e` is still text.
- Recommended: poll the process files until the one with the planned `sessionId` shows the planned pane and `status` idle (cap about 60 s), keeping the text check only to name a trust or not-found screen as the reason.
- Unverified: that `--resume` keeps the same sessionId in the process file (the `--bg` help says "under the same ID").

## Faults a user feels

- Wrong pick: one session per git repo (choose_sessions.py:90-102), so a planner, worker and evaluator in one repo lose two of three unless `keep` is typed.
- Wrong place: any idle shell is reused, panes are swapped for the pet, the old pane is ignored.
- Wrong state: no `--permission-mode`, no `--agent` on resume.
- Slow, one after another: up to 5 s per pane (apply.sh:80-85), up to 2 s per pane (apply.sh:189-193), up to 15 s per terminal to attach (apply.sh:226-229), up to 10 s per terminal for the handle (apply.sh:233-243), a fixed 12 s in verify, one `ps` per live pane (live_tmux.py:69-73), one `date` per time (clock.py:9-12).
- Questions: one AskUserQuestion every run, one more per correction round, one more when journalctl fails.

## Permissions

- settings.json has no permission line for the skill; only skillOverrides `"restore-sessions": "user-invocable-only"` (settings.json:38). Every command of a restore goes to the auto-mode check. A Claude session cannot edit settings.json.

## Tests

- One test, `test/skills.bats:24-60`, on stand-ins (`test/fixtures/restore-sessions/bin/{tmux,pgrep,ps,journalctl}`): stop-time with a time argument, find-sessions on evals/shutdown-2026-10-15, plan's two rows, apply on a one-line ops.tsv, verify on a clean capture (PASS only).
- Not covered: journalctl, "open at stop", `--fix` and exit 3, splits/swaps/pets, new-session, wt and show, every FAIL path, keep-newest, ended-earlier.
- `evals/e2e.sh` (320 lines) is manual, uses real claude (four haiku runs at a $0.50 cap) on the private server `rs-e2e`; its prompt check `grep -qx '❯ *'` (e2e.sh:235) fails on a suggestion too. Its run time is unverified (not run).

## Sizes and leftovers

- Lines: apply.sh 360, layout.py 221, plan.py 155, verify_report.py 149, find_sessions.py 143, choose_sessions.py 134, resumed_pane.py 123, transcript.py 114, SKILL.md 106, live_tmux.py 90, corrections.py 61, plan_steps.py 58, captured_pane.py 46, stop-time.sh 40.
- Built twice: the resume line (apply.sh:205, resumed_pane.py:38-41); the shell-screen choice (apply.sh:178-184, captured_pane.py:25-29); the tmux `-L` wrapper (apply.sh:19, 42; live_tmux.py:40-42).
- SKILL.md:41-42 says plan.sh filters on `name`; it only shows it.
- Possibly dead: `test/fixtures/restore-sessions/bin/journalctl`, `evals/mid-task-2026-10-15`. `scripts/__pycache__/` sits in the skill folder.
- The restore-sessions bug list in `plans/research/code-audit-shell-scripts.md` is closed; its line numbers are stale. Still binding from it: file names, TSV columns, exit 3, the `--fix` grammar, the RS_* variables, no tmux kill command.
