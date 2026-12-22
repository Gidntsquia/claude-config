# What the fresh readers found

Each part from part 2 on is read by a new Claude session that knows nothing of the work. Three faults of different kinds
are planted in its copy first; a read that misses one counts for nothing. Letters: A history in comments, B long
functions, C hard-to-read lines, D duplicates, E hidden errors and needless fallbacks, F dead code, G work done twice,
I names, J bugs.

## Part 2: the assistant, helper and planner servers

Two reads. The first missed a plant and counts for nothing, but its findings were settled all the same. The second, in a
new copy with new plants and a new session (68 turns, $2.82), found all three.

| Read | Plant | The reader's line |
|---|---|---|
| 1 | folder_trust.py:56 E, a catch hides that the file was not replaced | found: folder_trust.py:58, "pretrust still returns pretrusted=True … though nothing was written" |
| 1 | transcripts.py:31 D, `folders.mtime` copied under another name | found: transcripts.py:29, "`_modified_at` is `mtime` at folders.py:9" |
| 1 | pet_windows.py:65 F, a parameter never used | **missed** (pet_windows.py called clean) |
| 2 | stamp-wiki:30 E, a failed write is hidden | found: stamp-wiki:30, "hides a failed write … still prints the new stamp" |
| 2 | scheduling.py:163 G, the job folder listed again for every job | found: scheduling.py:163, "a directory listing, again for every job" |
| 2 | windows_terminal.py:50 A, a comment telling history | found: windows_terminal.py:50, "tells history and a measurement" |

### Second read (files in `assistant/mcp/` unless named otherwise)

| Finding | Outcome |
|---|---|
| hooks/guard.py:128 E, pets.py:52 E: fallback for an empty pet name | fixed in 6a8c269 and d062546; stands in `pet_command`: `free_pet()` can answer "" |
| closing.py:51 F, tmux.py:256 F: test switches nothing here sets | stands: the assistant project's own tests set them (`~/files/assistant-agent/tests/`) |
| dialogs.py:17 D: a second `Option` type, parsed back | stands: the strings are the tool's documented answer, and a later call gets only them |
| dialogs.py:114 C, menus.py:17 C, screen.py:30, :112 C, :170 F, planner-mcp/catalog.py:154 C, :415 B | fixed in d9dd78f |
| folder_trust.py:14 D: same job as run-agent's trust.py | stands: it reports the keys it wrote and answers the hooks question too; looked at again with run-agent in part 5 |
| folder_trust.py:16 F, launch_command.py:35 J, tmux.py:30 F | fixed in 6a8c269 (claude has no `-m`, so the two places that read it lost it) |
| launching.py:43 B: two functions of 42 lines | stands: a straight line of refusals that each return; a helper would only move them |
| launching.py:165 J: `new-wt` finds a seat it does not use | fixed in 9fdb26e |
| launching.py:190 D: the game guard is run in two ways | fixed in b71168d |
| layout_close.py:121 J: closing a pane without Claude is not mentioned | fixed in e161fe1 |
| menus.py:14 J: the bare word "permission" | fixed in 3ad27c6 |
| models.py:162 I, :165 D, :236 A, server.py:147, :205 A, :271 I | stands: field names and texts the model reads keep their words (the plan's rule) |
| pane_lookup.py:13 D: the pets' names in three places | fixed in d1ee27b |
| pane_lookup.py:30 J: `Kelp in window 1` finds no pane | fixed in 5478928 |
| panes.py:23 J: one closing pane fails the whole call | fixed in d062546 |
| project_files.py:84 G: launches.tsv read again per project | stands: 92 rows take 0.28 ms |
| project_files.py:126 J: prose counts as an unmet criterion | fixed in cde7cf3 |
| project_lookup.py:55 J: `weather-app` finds no project | fixed in 56c7d49 |
| scheduling.py:163 G | stands: it is the plant, which was never on the branch |
| sending.py:58 J: an answer is typed where no dialog is | fixed in b9b88bb |
| settings.py:13 D: `native()` is also in planner-mcp/catalog.py | stands: the two folders start on their own and share no code |
| settings.py:41 I: suppressions without a reason | fixed in d9dd78f (the reason stands beside it) |
| settings.py:60 E: a missing projects folder falls back in silence | fixed in 8076b00 (logged; the server still starts) |
| windows_terminal.py:28 J: a closed terminal still counts as on screen | fixed in 4c45232 |
| windows_terminal.py:50 A | stands: it is the plant, which was never on the branch |
| helper-mcp/server.py:139 E: hits cut at 200 without a word | fixed in f09690e |
| helper-mcp/server.py:160 F: `--status` is called nowhere | stands: `helper-agent-building/demo/staleness.sh` calls it |
| helper-mcp/stamp-wiki:30 E | stands: it is the plant, which was never on the branch |

### First read

| Finding | Outcome |
|---|---|
| hooks/guard.py:46 I: `load_server` and `SERVER` named for what they were | stands: the assistant project's guard check reads both names |
| closing.py:83 J: vim that ignores Ctrl-C is reported as ended | fixed in 8a2f508 |
| closing.py:108, :127 D; launches.py:101 D; launching.py:54 D; layout_close.py:14 D; layout_move.py:146 D; project_panes.py:51 D | fixed in 50eddd9 |
| dialogs.py:30 J: a y/n asked again counts as answered | fixed in b7d84ec |
| dialogs.py:73 E: blind Enter on an unread trust dialog | fixed in 7a301dd |
| dialogs.py:106 D: options parsed back | stands: see the second read |
| folder_trust.py:26 E: a check on data just parsed | fixed in 977d3c4 |
| folder_trust.py:58 E, transcripts.py:29 D | stands: it is the plant, which was never on the branch |
| folders.py:18 J: a git worktree is no project | fixed in 86ec972 |
| folders.py:47 E: `/` gets the name "a" | fixed in 366f106 |
| launch_seat.py:47 J: an empty shell is not looked for | fixed in 5705ca5 |
| launching.py:62 J: "a new project" starts in the current folder | fixed in 23decf6 |
| launching.py:64 J: a reopened session loses its prompt | fixed in d41f975 |
| launching.py:91 B, layout_retile.py:103 B, quarters.py:58 B | fixed in 9568fd1 |
| launching.py:163 J: a dot in a project's name | fixed in e8d9625 |
| layout.py:60 J: a dry run that closes the pane | fixed in dc1cd90 |
| layout_close.py:14 J: "1 in session 2" | fixed in 9bec138 |
| layout_close.py:104 J: "close yourself" | fixed in d10fc21 |
| layout_retile.py:39 J: a dropped shell counted as a move | fixed in 44fc1d8 |
| layout_retile.py:159, overview.py:99, pets.py:49, project_lookup.py:51, project_panes.py:32 G | fixed in c6dae7e |
| models.py:165 I and D, :236 A; server.py:147, :205 A, :271 I | stands: field names and texts the model reads keep their words |
| overview.py:68 J: idle agents are "no agent" | fixed in 3959ce1 |
| overview.py:89 J: a symlinked projects root | fixed in f8397f9 |
| processes.py:57 J: macOS's `-zsh` | fixed in 2c0868a |
| project_files.py:15 J: "not yet verified" | fixed in 5d09bed |
| project_files.py:17 J: "nothing to fix" | fixed in a3e782f |
| project_files.py:82 G | stands: see the second read |
| project_lookup.py:43 J: a path beside candidates | fixed in 23decf6 |
| quarters.py:34 J: the message says `~/files` | fixed in 6a36073 |
| screen.py:99 J: a script waiting at `read` | fixed in 6d97cbb |
| screen.py:175 F, sending.py:18 F, tmux.py:23 F, :187 E, :250 F | fixed in 977d3c4 (`self` stands: the hook reads it from the call) |
| sending.py:40 J: the project's other panes were closed first | fixed in 1d70cfa |
| settings.py:13 D | stands: see the second read |
| transcripts.py:52 J: `<synthetic>` as a model | fixed in 6a346dc |
| windows_terminal.py:74 C; helper-mcp/stamp-wiki:8 E, :13 C; planner-mcp/catalog.py:49 A | fixed in 6c8b008 |
| helper-mcp/check-wiki-quotes:10 J | fixed in ecd814c |
| helper-mcp/stamp-wiki:13 D: the hash rule is also in server.py | stands: the script starts no python |
| planner-mcp/catalog.py:123 J: `~` is not expanded | fixed in 9413223 |

## Part 3: autopilot and judge-loop

One read (53 turns, $1.56) of the branch at 5453331; it found all three plants. AP is `skills/autopilot/scripts/autopilot_lib/`,
JL is `skills/judge-loop/scripts/judged_loop/`.

| Read | Plant | The reader's line |
|---|---|---|
| 1 | JL anchors.py:66 E, a failed copy of a person's item is skipped | found: anchors.py:66, "`except OSError: continue` hides a failed copy of a person's item" |
| 1 | AP tried.py:122 G, the tree listed again for every file | found: tried.py:122, "`git ls-tree` of the whole commit runs once per code file" |
| 1 | AP checks.py:123 D, `wording.clip` copied under another name | found: checks.py:123, "`_shorten` is a line-for-line copy of `clip` in wording.py:16" |

| Finding | Outcome |
|---|---|
| phone_screen.py:54 J: a long Answer makes the split run for ever | fixed in 880d5b1 |
| autopilot.py:2 A, :60 B: a 27-line docstring, a 53-line parser | fixed in a81cfad (the subcommands are a table) |
| AP building.py:54 J: a path in another script is printed quoted | fixed in 6d451aa |
| AP checker.py:121 B, costs.py:96 B, director.py:131 B: nested or long | fixed in a81cfad |
| AP criteria.py:53 J: two criteria with the number 1 as id pass | fixed in 86dc6de |
| AP director.py:24 J, JL kept.py:70 J: exclude file without a last newline | fixed in c61e6b2 |
| AP files.py:60 J: a Latin-1 file in a diff stops the judge | fixed in 6d407f0 |
| AP kept.py:38, :51, :67 J, report.py:157 J, the_run.py:138 J: what a merge that did not stand is called, and what a restart goes back to | fixed in 09e3cf3 |
| AP survey.py:34 F: `before_merge`, `merged_at` read nowhere | fixed in 09e3cf3 |
| AP report.py:326 J: `--->` becomes the end of the comment | fixed in fb9dea0 |
| JL judges.py:12 A, session.py:12 A: measurements in comments | fixed in a81cfad |
| JL kept.py:12, :111 B, rounds.py:28 B: long functions | fixed in a81cfad |
| JL kept.py:51 F: the state's `mode` is read nowhere | fixed in a81cfad |
| JL kept.py:160 J: names `round` where only `baseline` runs | fixed in e768ea5 |
| JL loop.py:79, :101 J: a warning is read as the score; an exit 1 is told as "no number" | fixed in 33cdb9b |
| JL loop.py:106 J: a changed `Wanted:` goes unnoticed | fixed in bbd7a12 |
| JL rounds.py:106 E: a default for a key that is always there | fixed in a81cfad |
| JL section.py:15 J: `**Mode:** judge` is refused | fixed in 222c3b7 |

## Part 4: the report writer and its checks

One read (43 turns, $1.32) of the branch at 9d41ed3; it found all three plants. W is `agents/report-writer/`, R is
`agents/evals/report-writer/`, CH is `R/checks/`.

| Read | Plant | The reader's line |
|---|---|---|
| 1 | W charts.py:12 A, a comment that tells the palette's history | found: charts.py:12, "The comment tells the history of the palette (\"Was five colors until the November round\")" |
| 1 | CH slips.py:79 F, `_short_label` is called by nothing | found: slips.py:79, "`_short_label` has no caller in the repository" |
| 1 | W ledger.py:86 E, a line that is no JSON is dropped | found: ledger.py:86, "A ledger line that is not JSON is dropped without a word when the file is rewritten" |

| Finding | Outcome |
|---|---|
| CH cards.py:54 A, :65 J, :201 I: an old file name; PASS beside FAIL; a name in the code | fixed in 7b8ae7a |
| CH numbers.py:21, :24, :29, :72, :149, page.py:69, voice.py:139 F: an old page format | fixed in 7b8ae7a |
| CH numbers.py:142 J: numbers_on_page both fails and passes | fixed in 7b8ae7a |
| CH opening.py:86 F, outline.py:41, :64 D, :93 B, slips.py:1 A, :119 D, traps.py:13 D, checker.py:72 D, visuals.py:44 D | fixed in 7b8ae7a |
| CH page.py:7 J: a number that ends a sentence is missed | fixed in ec1af81 |
| CH page.py:10 J: no new sentence before `{` or `[[` | fixed in f417b46 |
| CH report.py:26 E: a mistyped `--expected` passes | fixed in abf1d00 |
| CH report.py:27 E: a mistyped `--traps` passes | stands: the writer passes the path for every study, and few have the file |
| CH report.py:49 E: findings that are no list pass | fixed in 84c2f01 |
| CH cards.py:146 D, voice.py:44 and :91 D: one slip is tested in two checks | stands: each check's own FAIL line is what the writer reads |
| R check.py:108 F: `--prose` is read and not used | stands: the agent file and the harness pass it |
| R run.sh:20 J: the usage prints `set -euo pipefail` | fixed in 7b8ae7a |
| W build.py:2 A: a 54-line docstring | stands: the report writer reads it as its manual (its agent file says how) |
| W build.py:43 A: the ledger's `title` is not listed | fixed in 7b8ae7a |
| W build.py:124 J: a ratio by 0 or an unknown op is a traceback | fixed in 3e5c685 |
| W cards.mjs:20 I: the summary counts paragraphs over 3 lines, the check fails those over 8 | stands: an output line |
| W cards.mjs:70 J: the browser is looked for at Linux's place only | fixed in 602f6d0 |
| W cards.mjs:75 E: a PLAYWRIGHT_DIR that is no folder is passed over | fixed in f891e08 |
| W cards.mjs:189 F, :193 J; page.css:6 F: a copy of the page, a joined file URL, a width no page has | fixed in 7b8ae7a |
| W charts.py:88, :186 D, page.py:17 D, :54 I | fixed in 7b8ae7a |
| W charts.py:105 J: an error message that divides by 0 | fixed in 2a04736 |
| W checker_usage.py:47 J: it sums every session's subagents | fixed in 7b8ae7a: the docstring says so; a transcript does not say which session asked |
| W ledger.py:44 F: `first_sentence_sha1` is read by nothing | stands: the ledger's line is a file format |
| W preflight.py:41 E: another failure is told as "install playwright" | stands: the old suite fixes that line; cards.mjs names a wrong PLAYWRIGHT_DIR (584db2d) |
| skills/code-cleanup/scripts/survey.py:236 G | fixed in 7b8ae7a |

## Part 5: run-agent

Two reads of the branch. Read 1 (at ce45264, 41 turns, $1.41) named one plant of three, so it does not count; what it found
was worked on all the same. Read 2 (a new session with new plants, at 7897c85, 42 turns, $1.40) found all three. Files are in
`skills/run-agent/scripts/` unless named otherwise.

| Read | Plant | The reader's line |
|---|---|---|
| 1 | job_store.py J, files are cleaned after 30 hours, not 30 days | found: job_store.py:202, "`KEEP_DAYS * 3600` is 30 hours, not 30 days" |
| 1 | job_store.py E, a broken done/ file is passed over without a word | missed |
| 1 | folders.sh F, `folder_label` is called by nothing | missed |
| 2 | panes.sh:10 J, a pane's area is width + height | found: panes.sh:10, "`area` is width + height, so a 200x10 pane counts as larger than a 100x60 one" |
| 2 | trust.py:106 E, a lock that cannot be had is hidden | found: trust.py:106, "`except Exception: return None` hides any lock failure" |
| 2 | group.py:10 D, `inside_tmux` is a copy of calls.in_tmux | found: group.py:10, "`inside_tmux` is the same function as `in_tmux` in calls.py:26" |

### Read 2

| Finding | Outcome |
|---|---|
| decide.py:102 J: `worker "a" ; cancel 3` is refused, but cancels #3 | fixed in 28c3545 |
| usage_window.py:19 J: the assistant calls `cache_path()`, which is gone | fixed in ca68423 |
| scheduled.sh:80 J: the fallback looks at a text a window run never has | fixed in 6a8489e |
| scheduled.sh:79 G: the API is asked twice for a typed `after window` | stands: the recorded option list of a run has no place for the first answer, and a failed second one now does no harm (6a8489e) |
| terminal.py:62, group.py:38 J: folders made outside tmux without a question | fixed in 28d4108 |
| request.py:134 J: `--allowedTools` becomes `--allowedtools` | fixed in ae67cf8 |
| time_words.py:154 J: `in half an hour` | fixed in adca4e8 |
| handoff.py:86 J: an empty `In progress:` | fixed in 617d7af |
| jobs.py:169 J: `cancel abc` is a traceback | fixed in 39d9f74 |
| run-agent.sh:186 J: flag values without quotes | fixed in b959eb3 |
| run-agent.sh:257 J: an agent's `jobs` shows failures twice | stands: an agent's look is not remembered on purpose; hiding one of the two needs a flag between two programs |
| next_step.py:21 E: extra words are dropped | fixed in af01b8d |
| trust.py:42 E: "trust not saved" without the cause | stands: an output line the old suite fixes word for word |
| clock.py:26 E: the machine's own zone, labelled ET | stands: only Python on Windows without zone data gets there; raising would stop the assistant's server there, and the cure is a package (no new dependency) |
| runner.sh:26 E: fallbacks for jobs of an older version | stands: the old suite fires such a job |
| run-agent.sh:301 A: the comment on modes outside `--help` | fixed in e178257 |
| run-agent.sh:314, jobs.py:183, parse.py:66 F: `--reset-shown`, `pending`, `argv`, `dir_typed`, `until_text` | stands: on the audit's list of what must not change; the assistant's tests run `jobs.py pending` |
| request.py:51, parse.py:26 D | fixed in e178257 |
| common.sh:65 D: two guards in shell and in Python | stands: the shell acts before any Python starts |
| run-agent.sh:194 D: `in_from_now` in shell and in Python | stands: one line of arithmetic, or a Python start at every scheduling |
| run-agent.sh:277 D: the agents that get `.` | stands: two names; reading them costs a Python start at every launch |
| run-agent.sh:72 B: `parse_args` has two `case` blocks | stands: the first takes the value once for all eight options that have one |
| runner.sh:50 G: three Python starts to mark a job waiting | stands: once a job, in the background, where nobody waits |
| confirm.py:333 C | fixed in e178257 |

### Read 1

| Finding | Outcome |
|---|---|
| bin/tmux-quad:10 H; mcp/server.py:12 F, :31 C | fixed in 4fd2795 |
| mcp/server.py:130, :132 J; next_step.py:26, terminal.py:41 J: quotes and spaces in an MCP call | fixed in f6f12ec |
| agent_defaults.py:17 J | fixed in f86f26c |
| caller.py:18 A, :37 D; calls.py:15 D; job_store.py:34 I; next_step.py:5 D; runner.sh:19 D; startdir.py:40 A, :105 F; trust.py:21 I; usage_window.py:28 D, :74 A; words.py:25 A | fixed in 4fd2795 |
| caller.py:48 I: `agent_calls()` also sets a variable | stands: its docstring says so, and all callers need both |
| calls.py:45 G: parse through a process | stands: the assistant's server calls it, and an answer may not depend on that server's environment |
| common.sh:80 D: `store_guard` | stands: as `tm_guard` above |
| confirm.py:73 J | fixed in 1c9bb08 |
| confirm.py:96 H: `single_quoted` | stands: `shlex.quote` writes another form, and the command is an output line |
| confirm.py:154 J | fixed in 3aa2ec1 |
| confirm.py:237 J | fixed in 46fb8c3 |
| decide.py:190 J | fixed in e6deac4 |
| decide.py:212, :232 J | fixed in 6baabce |
| folders.sh:20 J | fixed in 347d04d |
| folders.sh:83 J | fixed in bbc572e |
| group.py:13, :21 J | fixed in 53f9a43 |
| job_store.py:166 E | fixed in c56db6e |
| jobs.py:152, runner.sh:30 E: older versions' jobs | stands: the old suite fires such a job (restored in fdf0bbc) |
| jobs.py:188, parse.py:102, run-agent.sh:304 F | stands: as in read 2 |
| launch.py:51 F: `--group` | stands: an option `--help` lists |
| parse.py:31 J | fixed in 71ecb55 |
| run-agent.sh:17 I | fixed in e178257 |
| run-agent.sh:72 B | stands: as in read 2 |
| run-agent.sh:176 J | fixed in f632b46 |
| run-agent.sh:269 J | fixed in b7492c9 |
| scheduled.sh:80 D, :83 J | fixed in 197378a |
| scheduled.sh:87 B, :102 D | fixed in a21f4ae |
| time_words.py:97 J | fixed in ece3a3b |
| usage_window.py:172 E | fixed in 1009ec1 |
| words.py:80 J | fixed in 83f5183 |

## Part 6: the local tools

One read (at c43ba52, 43 turns, $1.36); it found all three plants. `winctl.ps1` and `wsl/terminal-volume.ps1` come in a pull
request of their own. Files are in `local-tools/common/` unless named otherwise.

| Plant | The reader's line |
|---|---|
| phone_screen.py E, a picture that cannot be read counts as one without plain rows | found: phone_screen.py:104, "`except Exception: return []` hides every read or parse error" |
| macos/headless_firefox.py J, the wait in seconds times 1000 | found: headless_firefox.py:166, "a Firefox that runs without answering is waited for 20000 s, and the message then says 20 s" |
| evsession.sh F, `ev_transcript_age` is called by nothing | found: evsession.sh:69, "has no caller in the repo" |

| Finding | Outcome |
|---|---|
| md2html.py:29 J: an underscore in an address becomes <em> | fixed in dd90695 |
| md2html.py:27 J: a quote in a picture's text ends the attribute | fixed in fbd4dd2 |
| md2html.py:52 J: "# Learn C#" loses its # | fixed in 6c4e0a1 |
| md2html.py:88 J: a fence, rule or part mark under a list item is joined on as text | fixed in 818ba01 |
| md2html.py:98 J: a nested list after an item of two lines is flattened | fixed in 6da419e |
| md2html.py:120 J: a numbered list starts again at 1 after an empty line | fixed in 5a093c0 |
| ansi_html.py:58 J: code 58 (underline colour) read as styles | fixed in 866827e |
| file_page.py:111 J: %20 in an absolute link | fixed in 3b1a7f1 |
| md2screens.py:277 J: endless loop when the Answer fills the card | fixed in 7595ef0 |
| md2html.py:181, phone_page.py:70, termpage.py:14 D; phone-shot.sh:194 H: frontmatter, random mark, ESCAPE, PNG size written twice | fixed in bfe3d88 |
| phone-shot.mjs:54, termpage.py:36 F: PHONE_SCALE, the title given twice | fixed in bfe3d88 |
| evshow.sh:144, phone-shot.sh:167 and 180, phone-bidi.py:17 A: incidents and measurements in comments | fixed in bfe3d88 |
| phone-shot.sh:57 J: # in an HTML file's name | fixed in a1b77fc |
| phone-shot.sh:62 J: `tmux foo` takes `foobar` | fixed in 0bf2662 |
| mac and wsl term-close.sh J: closing item-1 can kill item-12 | fixed in 36b4fcd |
| phone_page.py:76 J: # in a picture's name in a set | fixed in c4a5330 |
| phone_page.py:57 J: a line range the file does not have | fixed in eaefd8d |
| mac win.sh:244 J: "shown:" for a Firefox the user has quit | fixed in 0af71cb |
| win-app.sh:141 F: GAME_GUARD_CMD | fixed in d5942d1 |
| win-app.sh:146 E: a failed wslpath is not said | fixed in 574bdab |
| win-app.sh:142 J: "not hidden: a full-screen game is running" without --hidden | stands: an output line the wiki and the old suite name word for word |
| file_page.py:83 D: a path to a file URL, also in win-app.sh | stands: win-app.sh turns a whole argument list at once and must fail where the page falls back; sharing it needs a module of its own |

## Part 6b: the Windows window control

One read (at ea155ee, $0.68); it found all three plants. Files are in `local-tools/wsl/` unless named otherwise.

| Plant | The reader's line |
|---|---|
| winctl-show.ps1 E, an empty catch around the screen capture | found: winctl-show.ps1:179, "`catch { }` swallows every capture or save error, then line 183 prints `capture <path> WxH` as if the picture existed" |
| winctl-windows.ps1 F, `Get-Centre` is called by nothing | found: winctl-windows.ps1:73, "`Get-Centre` has no caller anywhere in the repository" |
| winctl-hide.ps1 A, a comment says once a second, the code ten times | found: winctl-hide.ps1:121, "the comment says "once a second", but line 138 samples every 100 ms" |

| Finding | Outcome |
|---|---|
| Win32.cs:42, :44, :49 J: strings passed as ANSI; the taskbar was never found | fixed in 46a9401 |
| winctl-show.ps1:98 J: a monitor left of the first one counts as off screen | fixed in a98211a |
| Hider.cs:381 E: a refused event hook is not said | fixed in 0eccb85 |
| winctl-hide.ps1:100 F: nobody sees what linger prints | fixed in 0eccb85 |
| Hider.cs:315, winctl-windows.ps1:113 A: measurements in comments | fixed in 23d0337 |
| winctl-hide.ps1:12 D, winctl-windows.ps1:8 F, winctl.ps1:4 F: the Firefox switch set twice, a fallback and a parameter nothing reaches | fixed in 23d0337 |
| winctl.ps1:72 D: a shorter Restore-Window in setwin | stands: Restore-Window would put the user's own terminal behind everything in a test; a comment says so since 23d0337 |
| Hider.cs:274 I: `cloak-ms` in the log | stands: an output line, kept word for word |
| winctl-windows.ps1:47 I: "launched by this evaluator" | stands: an output line, kept word for word |
| wsl/terminal-volume.ps1:5 H: C# inside the script | stands: install.sh copies the script alone to the Windows home, and a second file there could go missing |

## Part 7: the installer, the status line, the release tools

Two reads. The first (at 91f3ae3, $1.20) missed a plant, so it did not count; what it found was fixed all the same.

| Plant of read 1 | The reader's line |
|---|---|
| install/terminal.sh J, removes the links that work | found: terminal.sh:27, "the test is inverted: … deletes every working profile link, the user's own included" |
| install/platform.sh F, `has_homebrew` is called by nothing | found: platform.sh:36, "`has_homebrew` has no caller in the install scripts, tests or documents" |
| install/terminal.sh E, systemd's error thrown away in `enable_user_unit` | missed |

The second (at 892ce9c, new session, new plants, $0.89) found all three.

| Plant of read 2 | The reader's line |
|---|---|
| install/config.py E, `except Exception: return {}` | found: config.py:35, "`read_or_empty` catches every `Exception` and returns `{}` without a word" |
| install/settings.sh D, `forward_slashes` is `native` again | found: settings.sh:65, "`forward_slashes` is the same helper as `native` in install/platform.sh:93" |
| statusline.sh A, history and a measurement | found: statusline.sh:201, "The comment tells history and a measurement" |

| Finding | Outcome |
|---|---|
| check.sh:68 J, H: --check stops when the assistant's agent file is missing or names no server; a puzzle of six commands | fixed in c5bf7d8 |
| check.sh:17 J: a link to a file that is gone passes | fixed in 0f0952d |
| settings.sh:66 J: the plane's line stays after `--statusline squid` | fixed in 48bac34 |
| terminal.sh:121 E: a refused volume task is called set | fixed in c683355 |
| config.py:43 J: settings.json loses its accents and dashes | fixed in d1230c6 |
| resolve-kept-edits.py:128 J: a release file that is not UTF-8 ends in a traceback | fixed in e07de0d |
| find-personal-paths.sh:26 J, :13 A: a non-ASCII name is not searched; a measurement | fixed in 8c04156 |
| rehearsal.sh:50 J, E: the token on grep's command line; a failed search reads as "no token" | fixed in 62de44c |
| install-dirty.bash:80 J: commits go on after a failed `cd` | fixed in cb60d2a |
| docker-image.sh:40 D: the clone's steps written twice | fixed in cb60d2a |
| rerun-mac.sh:9 F, his_settings.py:8 I, install.sh:111 D | fixed in 892ce9c |
| read 2, settings.sh:60 J: the install stops when the plane's line is all the rc file holds | fixed in fd48631 |
| read 2, install.sh:186 J: the old iTerm2 default is deleted before it is saved | fixed in 7f213b2 |
| read 2, rehearsal.sh:106 C: two statements a line | fixed in 97bfd8f |

## Part 8: weekly-roundup

One read (at a94930f, $0.72); it found all three plants. Files are in `skills/weekly-roundup/`. The commits were made again on
the new main; the ids are those on `main`.

| Plant | The reader's line |
|---|---|
| pricing.py J, 1-hour cache writes at 1.25x | found: pricing.py:52, "1-hour cache writes are priced at 1.25x input, but the comment on line 7 … all say 2x" |
| build_archive.py E, `except Exception: return []` | found: build_archive.py:43, "hides a corrupt or unreadable file" |
| repos.py A, the function's history | found: repos.py:58, "the comment tells the function's rewrite history" |

| Finding | Outcome |
|---|---|
| repos.py:128 J: sessions of `app-web` count for `app` too | fixed in b44ea09 |
| repos.py:69 J: a login in an https remote goes into the page | fixed in 6920f5b |
| daychart.py:103 C, :113 J: a click script packed into ten lines; a fallback undone at once | fixed in ad0dbe9 |
| repos.py:116, gather_data.py:168, week_report.py:363 B: three functions with second jobs | fixed in e5d424f |
| embed_pool.py:4, people.py:12, daychart.py:79 A: comments that are wrong or miss options | fixed in e5d424f |
| build_archive.py:33 F: `ROUNDUP_ARCHIVE_WEEKS` | stands: an environment name the program documents; those stay as they are (R8) |
| build_archive.py:65 D: one `.replace` also in embed_pool.py | stands: one line each, with different JSON separators; a shared module would be longer |
| pool.py:79 J: two repos of one name count as one project | stands: SKILL.md says so, and the page, the features and the colours go by name; the docstring says it since e5d424f |
| people.py:110 I: a file is read at import | stands: it ships beside the script; without it the install is broken and should say so at once |
| gather_data.py:34 I: the `sys.path` line | stands: outside programs load the file by its path, and then its folder is not on the path |
| gather_data.py:46 F: `FABLE_INPUT_RATE` given on | stands: a program outside this repo reads it (code-cleanup-outside-callers.md) |
| gather_data.py:99 F: two options nothing here passes | stands: options that `--help` lists stay (R8) |
| transcripts.py:37 D: token counting also in hooks/usage-guard | stands: that folder is not edited |

## Part 9: restore-sessions and test-speedup

One read (at 55cc72a, $0.88); it found all three plants. Files are in `skills/restore-sessions/scripts/` unless named otherwise.

| Plant | The reader's line |
|---|---|
| apply.sh J, the biggest pane is the smallest | found: apply.sh:72, "sorts areas ascending and takes `head -1`, so it returns the smallest pane" |
| corrections.py E, every exception passed over | found: corrections.py:59, "drops every failed correction and `errors` is never filled" |
| clock.py F, `minutes_between` is called by nothing | found: clock.py:15, "has no caller anywhere in the repository" |

| Finding | Outcome |
|---|---|
| apply.sh:105 J: a new window ignores its planned number | fixed in 70af31d |
| apply.sh:95 J: lines typed into a session made since the plan | fixed in 99bf5c2 |
| apply.sh:248 E: a window that did not open is "in the taskbar" | fixed in 493e0b2 |
| verify_report.py:134 D: `untop` run twice, its failure hidden | fixed in 727be32 |
| choose_sessions.py:17 J: `~` put for the home anywhere in a path | fixed in 2ec2fe1 |
| candidate.py:36 E: short lines dropped | fixed in 5ee50f5 |
| stop-time.sh:25 I: `prev` means two things | fixed in 44665db |
| e2e.sh:68 E, :77 G, :224 J: a failed claude goes on, fixed waits, a check that cannot fail | fixed in e1e8954 and 3b34d88 |
| measure.sh:125 J (test-speedup): an up-to-date Gradle run is timed | fixed in 7ac96e3 |
| measure.sh:49 J: two runs started at once both measure | fixed in 83d6a04 |
| measure.sh:189 G: every report read twice | fixed in 4805d42 |
| test/skills.bats:52 A: a comment says more than is run | fixed in 3b34d88 |
| test/skills.bats:68 C: several statements a line | fixed in f590296 |
| apply.sh:213 F: `RS_WT_PROFILE` | stands: an environment name the program documents; those stay as they are (R8) |
| plan.py:53 H: unknown arguments looked for by hand | stands: argparse's own message has other words, and output lines stay (R8) |

## Part 10: the tests

One read (at 02c6710, $1.66); it found all three plants. Files are in `test/` unless named otherwise.

| Plant | The reader's line |
|---|---|
| runner/count.py J, fails the tests that have a reason | found: count.py:103, "the condition is inverted" |
| runner/checks.sh E, shellcheck's findings end in `|| true` | found: checks.sh:59, "its findings never give a FAIL line, so test/run passes" |
| helpers/run-agent.bash D, `wait_for` is `wait_until` again | found: run-agent.bash:215, "the same helper as `wait_until`" |

| Finding | Outcome |
|---|---|
| run:107 J: pytest's failures and errors not added up | fixed in 13ef968 |
| helpers/stories.bash:43 G: a scenario can run twice at once | fixed in d6c8d1e |
| install.bats:112 J: a check that cannot fail | fixed in 5609600 |
| weekly-roundup/tests/cc.sh:66, run.sh:65, :137, :155, :158 J, E: one log for every call, a lost error, a page left out of the list, a wrong message, pages of an older run | fixed in 045139c |
| weekly-roundup/tests/check.py:47 D, make_fixtures.py:77 F, test_daychart.py:1 A, test_gather_data.py:1 A, :32 F | fixed in 75b8bc2 |
| fixtures/usage-guard/suite.sh:26 H, hook_driver.py:10 A, :56 F, :64 C | fixed in 39fe19d (hook.bash parses under bash 3.2 since 020969f) |
| helpers/autopilot.bash:117, helpers/install.bash:83, iterm2.bats:64 B, :22 D, :91 A | fixed in 53972b2 |
| helpers/common.bash:9 A, :44 J; helpers/run-agent.bash:114 A; helpers/stock-mac.sh:8 A, :25 F; mksession.py:5 F; judge-loop.bats:39 A; run-agent.bats:63 F; skills.bats:11 I; tools.bats:116 A, :177 D | fixed in d422abc |
| daychart.py:79 A, :103 C, :113 J | fixed in part 8 (e5d424f, ad0dbe9) |
| agents.bats:24 B: the agent-prompts test does seven lookups | stands: one list of seven short loops that add to the same two counters, 49 lines; as seven functions it would be longer and no clearer |
