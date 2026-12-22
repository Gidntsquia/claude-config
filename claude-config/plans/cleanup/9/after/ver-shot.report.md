## Panes after the run (window x pane)

| window | pane 1 | pane 2 |
|---|---|---|
| 0:1 | claude 00000001 (~/work/alpha) | vim (was already here) |

## Checks (capture-pane, ~12 s after the last resume)

- PASS 0:1.1 claude 00000001: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/alpha' && claude --resume 00000001-1111-4000-8000-000000000001 --model x
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
    > second

Captures: /tmp/rec9/ver/capture-<pane>.txt (Claude screen) and capture-<pane>-shell.txt (shell screen)
Screenshot: /tmp/shot-restore-sessions.png
Windows Terminal window "tmux 0 (restored)" (tmux 0): frontmost (attached: yes)
Windows Terminal window "t" (tmux 1): skipped

## Not reopened
- 00000009 ~/work/x: why not

## Stopped mid-task (say `continue` in that pane)
- none

## Agent or model differs from the transcript
- none
